#include "tele/tele_sealed_rich_send_plan.h"

#include <array>
#include <iostream>
#include <limits>
#include <map>
#include <memory>
#include <vector>

namespace {

int Checks = 0;
int Failed = 0;

void Check(bool condition, const char *name) {
	++Checks;
	if (!condition) {
		++Failed;
		std::cerr << name << '\n';
	}
}


}

int main() {
	using namespace Tele;
	{
		struct Binding { std::uint64_t account = 0, peer = 0; };
		struct Batch { Binding binding; };
		struct Request { std::uint64_t account = 0; bool finished = false; };
		auto pending = std::map<int, std::shared_ptr<Batch>>();
		auto requests = std::map<int, std::weak_ptr<Request>>();
		pending[0] = std::make_shared<Batch>(Batch{ { 41, 101 } });
		Check(SealedRichAccountOccupied(41, pending, requests) && !SealedRichAccountOccupied(42, pending, requests),
			"all peers on the same account share one slot, a different account is independent");
		auto request = std::make_shared<Request>(Request{ 41 });
		requests[1] = request;
		pending.clear();
		Check(SealedRichAccountOccupied(41, pending, requests), "outstanding transport retains account slot after cancellation starts");
		request->finished = true;
		Check(!SealedRichAccountOccupied(41, pending, requests), "terminal result releases account even while callbacks hold their reference");
		request.reset();
		Check(!SealedRichAccountOccupied(41, pending, requests), "discarded requests cannot retain a slot");
	}
	for (const auto error : { "FLOOD_WAIT_12", "FLOOD_PREMIUM_WAIT_12", "SLOWMODE_WAIT_12" }) {
		Check(SealedRichFloodDeadline(error, 25) == 12025, "honor the complete server-supplied wait");
	}
	for (const auto error : { "", "PEER_FLOOD", "FLOOD_WAIT_0", "FLOOD_WAIT_-7", "FLOOD_WAIT_5x",
			"FLOOD_WAIT_4294967296", "ERROR_12" }) {
		Check(SealedRichFloodDeadline(error, 25) == 0, "terminal errors without a valid duration do not invent a timer");
	}
	Check(SealedRichFloodDeadline("FLOOD_WAIT_2", std::numeric_limits<std::int64_t>::max()) == 0, "wait arithmetic cannot overflow");
	for (auto count = 1; count <= 64; ++count) {
		auto cursor = SealedRichSendCursor{ .count = count };
		auto now = std::int64_t(100);
		for (auto i = 0; i < count; ++i) {
			Check(cursor.ready(i), "a fresh single or first part is ready immediately");
			Check(!cursor.begin(i) && !cursor.acknowledge(i, now), "no wire authorization or ack before reservation");
			Check(!cursor.reserve(i + 1) && cursor.reserve(i), "reserve only the expected part");
			Check(!cursor.reserve(i) && !cursor.advance(now), "duplicate preparation cannot overtake a reservation");
			Check(!cursor.acknowledge(i, now), "queued local request is not a server acknowledgement");
			Check(cursor.begin(i) && !cursor.begin(i), "wire request is authorized exactly once");
			Check(!cursor.reserve(i + 1) && !cursor.advance(now + 999999), "wall clock alone does not submit the next request");
			Check(!cursor.acknowledge(i + 1, now) && !cursor.acknowledge(i - 1, now), "stale and out-of-order acknowledgements ignored");
			Check(cursor.acknowledge(i, now) && !cursor.acknowledge(i, now), "one matching server acknowledgement advances once");
			if (i + 1 < count) {
				Check(cursor.phase == SealedRichPhase::Waiting && !cursor.ready(i + 1), "one successful ack starts cooldown");
				Check(!cursor.advance(now + kSealedRichPartDelay - 1), "an early timer cannot send");
				now += kSealedRichPartDelay;
				Check(cursor.advance(now) && !cursor.advance(now), "one timer opens a single next-part reservation");
			}
		}
		Check(cursor.phase == SealedRichPhase::Complete && !cursor.advance(now), "completion requires every server ack");
		Check(!cursor.reserve(0) && !cursor.reserve(count), "completed batch never restarts");
	}
	for (auto stopAt : { SealedRichPhase::Ready, SealedRichPhase::Reserved, SealedRichPhase::InFlight, SealedRichPhase::Waiting }) {
		auto c = SealedRichSendCursor{ .count = 3 };
		if (stopAt != SealedRichPhase::Ready) Check(c.reserve(0), "prepare stopping fixture");
		if (stopAt == SealedRichPhase::InFlight || stopAt == SealedRichPhase::Waiting) Check(c.begin(0), "prepare in-flight fixture");
		if (stopAt == SealedRichPhase::Waiting) Check(c.acknowledge(0, 1), "prepare waiting fixture");
		c.stop();
		Check(!c.ready(0) && !c.reserve(1) && !c.begin(0) && !c.acknowledge(0, 1) && !c.advance(5000),
			"failure, timeout, context change or cancellation prevents all further parts including a late ack");
	}
	for (auto count : { -1, 0, 65, std::numeric_limits<int>::max() }) {
		auto c = SealedRichSendCursor{ .count = count };
		Check(!c.reserve(0) && !c.begin(0), "invalid group cannot reach the wire");
	}
	{
		auto c = SealedRichSendCursor{ .count = 2 };
		Check(c.reserve(0) && c.begin(0), "prepare clock edge fixture");
		Check(!c.acknowledge(0, -1) && !c.acknowledge(0, std::numeric_limits<std::int64_t>::max()),
			"invalid clocks cannot overflow a deadline or authorize another part");
	}
	Check(SealedRichSendCapacity(0, 0, 0, 1, 3202), "empty queue accepts one transport part");
	Check(SealedRichSendCapacity(15, 960, 0, 64, 64 * 3202), "last group and exact1024 part bound accepted");
	Check(!SealedRichSendCapacity(16, 0, 0, 1, 3202), "full group budget rejects next group");
	Check(!SealedRichSendCapacity(std::numeric_limits<std::size_t>::max(), 0, 0, 1, 3202), "extreme group count safely rejected");
	Check(SealedRichSendCapacity(0, 1023, 0, 1, 3202), "exact final part budget accepted");
	Check(!SealedRichSendCapacity(0, 1024, 0, 1, 3202), "full part budget rejects additional part");
	Check(!SealedRichSendCapacity(0, 961, 0, 64, 64 * 3202), "aggregate part overflow rejected");
	for (const auto parts : {std::numeric_limits<int>::min(), -1, 1025, std::numeric_limits<int>::max()}) {
		Check(!SealedRichSendCapacity(0, parts, 0, 1, 3202), "invalid accumulated part count rejected");
	}
	for (const auto parts : {std::numeric_limits<int>::min(), -1, 0, 65, std::numeric_limits<int>::max()}) {
		Check(!SealedRichSendCapacity(0, 0, 0, parts, 3202), "invalid incoming part count rejected");
	}
	Check(SealedRichSendCapacity(0, 0, kSealedRichSendByteLimit - 3202, 1, 3202), "exact combined byte budget accepted");
	Check(!SealedRichSendCapacity(0, 0, kSealedRichSendByteLimit - 3201, 1, 3202), "combined byte budget one over rejected");
	Check(SealedRichSendCapacity(0, 0, 0, 1, kSealedRichSendByteLimit), "exact incoming byte bound accepted");
	Check(!SealedRichSendCapacity(0, 0, 0, 1, kSealedRichSendByteLimit + 1), "incoming byte budget one over rejected");
	Check(SealedRichSendCapacity(0, 0, kSealedRichSendByteLimit, 1, 0), "zero-byte reservation does not overflow an exact byte bound");
	for (const auto bytes : {std::numeric_limits<std::int64_t>::min(), std::int64_t(-1), kSealedRichSendByteLimit + 1, std::numeric_limits<std::int64_t>::max()}) {
		Check(!SealedRichSendCapacity(0, 0, bytes, 1, 1), "invalid accumulated byte count rejected before subtraction");
		Check(!SealedRichSendCapacity(0, 0, 0, 1, bytes), "invalid incoming bytes rejected before subtraction");
	}
	Check(!SealedRichSendCapacity(0, 0, std::numeric_limits<std::int64_t>::max(), 1, std::numeric_limits<std::int64_t>::max()), "simultaneous extreme sizes cannot overflow capacity arithmetic");
	std::cout << Checks << " actual rich-send planner checks, " << Failed << " failed. Native queue routing and lifecycle require application testing.\n";
	return Failed ? 1 : 0;
}
