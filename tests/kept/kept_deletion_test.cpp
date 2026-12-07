#include "tele/tele_kept_expiry.h"
#include "tele/tele_kept_pending.h"
#include "history/history_item.h"

#include <QtCore/QFile>
#include <QtCore/QTemporaryDir>

#include <cstdio>
#include <optional>
#include <stdexcept>

namespace {

constexpr quint64 kPeer = 4275;
constexpr qint64 kMessage = 17;
constexpr qint32 kSent = 2'000'000'000;
constexpr qint32 kDay = 24 * 60 * 60;

void Check(bool result, const char *label) {
	if (!result) {
		throw std::runtime_error(label);
	}
}

void TwoLiveSessions() {
	auto first = Tele::KeptPendingDeletes();
	auto second = Tele::KeptPendingDeletes();
	constexpr auto time = 10000;
	constexpr auto sameId = 417;
	constexpr auto firstChannel = 721;
	constexpr auto secondChannel = 722;
	first.remember(firstChannel, sameId, time);
	second.remember(firstChannel, sameId, time + 1);
	second.remember(secondChannel, sameId, time + 2);
	second.remember(0, sameId, time + 3);
	Check(!first.take(secondChannel, sameId, time + 4), "Another account's channel marker is absent");
	Check(!first.take(0, sameId, time + 4), "Another account's non-channel marker is absent");
	Check(first.take(firstChannel, sameId, time + 4), "First live account receives later message content");
	Check(!first.take(firstChannel, sameId, time + 5), "Duplicate arrival on first account is ignored");
	Check(second.take(firstChannel, sameId, time + 6), "Background account still owns its matching deletion");
	Check(second.take(secondChannel, sameId, time + 6), "Second channel has a distinct message namespace");
	Check(second.take(0, sameId, time + 6), "An ordinary chat uses the non-channel namespace");
	first.remember(firstChannel, sameId, time + 7);
	second.remember(firstChannel, sameId, time + 7);
	first.clear();
	Check(!first.take(firstChannel, sameId, time + 8), "Clearing the first session drops pending work");
	Check(second.take(firstChannel, sameId, time + 8), "Clearing the first session leaves the other live session intact");
	auto slot = std::optional<Tele::KeptPendingDeletes>(std::in_place);
	slot->remember(firstChannel, sameId, time + 9);
	second.remember(firstChannel, sameId, time + 9);
	slot.reset();
	slot.emplace();
	Check(!slot->take(firstChannel, sameId, time + 10), "Restarting a session discards its unresolved deletion");
	Check(second.take(firstChannel, sameId, time + 10), "Restarting one account leaves the other account's pending work intact");
}

void ScopedMessageIds() {
	auto pending = Tele::KeptPendingDeletes();
	constexpr auto user = std::uint64_t(17);
	constexpr auto otherUser = std::uint64_t(18);
	constexpr auto channel = std::uint64_t(9001);
	constexpr auto id = std::int64_t(42);
	constexpr auto now = std::int64_t(300);
	pending.remember(user, id, now);
	Check(!pending.matches(otherUser, false, id), "Peer-specific deletion is absent in another private chat");
	Check(!pending.takeFor(otherUser, false, id, now), "Another private chat cannot consume a peer-specific deletion");
	Check(pending.matches(user, false, id), "History reconciliation matches the nominated private chat");
	pending.remember(0, id, now);
	Check(!pending.matches(channel, true, id), "Unqualified deletion is absent in a channel with the same message ID");
	Check(!pending.takeFor(channel, true, id, now), "A channel cannot consume an unqualified deletion");
	Check(pending.takeFor(user, false, id, now), "Private chat consumes the exact and unqualified marks together");
	Check(!pending.takeFor(user, false, id, now), "Duplicate notices are consumed exactly once");
	Check(!pending.matches(otherUser, false, id), "No unqualified mark remains for another conversation");
	pending.remember(0, id, now);
	pending.remember(channel, id, now);
	Check(pending.takeFor(otherUser, false, id, now), "Unqualified deletion matches an ordinary chat");
	Check(pending.takeFor(channel, true, id, now), "Channel retains its independent exact mark");
}

void PendingBounds() {
	using Pending = Tele::KeptPendingDeletes;
	constexpr auto start = 456000;
	constexpr auto channel = 11;
	auto pending = Pending();
	pending.remember(channel, 1, start);
	pending.remember(channel, 2, start);
	pending.remember(channel, 2, start + Pending::kLifetimeMs - 1);
	Check(pending.take(channel, 1, start + Pending::kLifetimeMs - 1), "Content arriving just before the limit is accepted");
	Check(!pending.take(channel, 2, start + Pending::kLifetimeMs), "A repeated deletion does not extend the timeout");
	pending.remember(channel, 2, start + Pending::kLifetimeMs + 1);
	Check(pending.take(channel, 2, start + Pending::kLifetimeMs + 2), "New observation after expiry can be matched");
	for (auto id = std::int64_t(1); id <= std::int64_t(Pending::kCapacity) + 1; ++id) {
		pending.remember(channel, id, start + 2 * Pending::kLifetimeMs + id);
	}
	const auto now = start + 2 * Pending::kLifetimeMs + Pending::kCapacity + 2;
	Check(!pending.take(channel, 1, now), "Oldest pending marker is evicted at capacity");
	Check(pending.take(channel, 2, now), "Eviction keeps the next oldest marker");
	Check(pending.take(channel, Pending::kCapacity + 1, now), "Newest pending marker can be matched");
}

void SaveFixture(
		const QString &path,
		quint64 owner,
		qint32 deadline,
		const QByteArray &text) {
	auto file = QFile(path);
	Check(file.open(QIODevice::WriteOnly), "Create account fixture");
	auto output = QDataStream(&file);
	output.setVersion(QDataStream::Qt_5_1);
	output << owner << kPeer << kMessage << quint8(deadline != 0);
	Tele::WriteKeptDeadline(output, deadline);
	output << text;
	Check(output.status() == QDataStream::Ok && file.flush(), "Persist fixture");
}

std::optional<QByteArray> RestoreFixture(
		const QString &path,
		quint64 owner,
		qint32 now,
		bool deleted) {
	auto file = QFile(path);
	Check(file.open(QIODevice::ReadOnly), "Reopen account fixture");
	auto input = QDataStream(&file);
	input.setVersion(QDataStream::Qt_5_1);
	if (!Tele::ReadKeptJournalOwner(input, owner)) {
		return std::nullopt;
	}
	auto peer = quint64();
	auto message = qint64();
	auto timed = quint8();
	input >> peer >> message >> timed;
	Check(peer == kPeer && message == kMessage, "Both accounts use the same chat and message IDs");
	auto deadline = qint32();
	Check(Tele::ReadKeptDeadline(input, timed != 0, deadline), "Read stored deadline");
	deadline = Tele::KeptArchiveDeadline(deadline, deleted);
	auto text = QByteArray();
	input >> text;
	Check(input.status() == QDataStream::Ok && input.atEnd(), "Restore complete fixture payload");
	return Tele::CanKeepDeletedUntil(deadline, now, false)
		? std::optional(text)
		: std::nullopt;
}

void AccountDeadlines() {
	constexpr auto ownerA = quint64(1001);
	constexpr auto ownerB = quint64(1002);
	constexpr auto deadlineA = kSent + kDay;
	constexpr auto deadlineB = kSent + 60 + kDay;
	constexpr auto manualDeletion = kSent + 120;

	auto directory = QTemporaryDir();
	Check(directory.isValid(), "Create isolated fixture directory");
	const auto first = directory.filePath("first");
	const auto second = directory.filePath("second");
	SaveFixture(first, ownerA, deadlineA, "first account");
	SaveFixture(second, ownerB, deadlineB, "second account");
	Check(!RestoreFixture(first, ownerB, manualDeletion, true), "Other account cannot restore first journal");
	Check(!RestoreFixture(second, ownerA, manualDeletion, true), "Other account cannot restore second journal");
	Check(RestoreFixture(first, ownerA, deadlineA - 1, true) == QByteArray("first account"), "First legacy deletion before chat expiry");
	Check(RestoreFixture(second, ownerB, deadlineB, true) == QByteArray("second account"), "Second legacy deletion at chat expiry");
	Check(RestoreFixture(first, ownerA, deadlineB + kDay, true) == QByteArray("first account"), "First legacy deletion after both chat timers");
	Check(RestoreFixture(second, ownerB, deadlineB + kDay, true) == QByteArray("second account"), "Second legacy deletion after both chat timers");
	Check(RestoreFixture(first, ownerA, deadlineA - 1, false) == QByteArray("first account"), "Legacy edit remains available before expiry");
	Check(!RestoreFixture(first, ownerA, deadlineA, false), "Legacy edit keeps its original chat deadline");
	const auto untimed = directory.filePath("untimed");
	SaveFixture(untimed, ownerA, 0, "no deadline");
	Check(RestoreFixture(untimed, ownerA, deadlineB, true) == QByteArray("no deadline"), "Untimed legacy deletion retains its payload");
}

void RetentionAndMedia() {
	Check(Tele::KeptRetentionDays({}, true) == 0, "Deleted messages default to indefinite local retention");
	Check(Tele::KeptRetentionDays({}, false) == 7, "Existing default for edit history is seven days");
	for (const auto deleted : { false, true }) {
		Check(Tele::KeptRetentionDays(u"1", deleted) == 1, "User can keep one day");
		Check(Tele::KeptRetentionDays(u"7", deleted) == 7, "Explicit seven days overrides indefinite deletion default");
		Check(Tele::KeptRetentionDays(u"30", deleted) == 30, "User can keep thirty days");
		Check(Tele::KeptRetentionDays(u"forever", deleted) == 0, "User can keep indefinitely");
	}
	const auto ordinaryPhoto = TestMedia();
	const auto timedPhoto = TestMedia{ 10 };
	const auto component = HistoryServiceSelfDestruct();
	Check(Tele::CanKeepDeletedItem(HistoryItem{}), "Ordinary text can be retained");
	Check(Tele::CanKeepDeletedItem({ &ordinaryPhoto }), "Ordinary attachment can be retained");
	Check(!Tele::CanKeepDeletedItem({ &timedPhoto }), "Per-media timer excludes attachment");
	Check(!Tele::CanKeepDeletedItem({ nullptr, &component }), "Self-destruct placeholder stays excluded");
	Check(!Tele::CanKeepDeletedItem({ &ordinaryPhoto, &component }), "A component excludes even unarmed media");
}

void DeadlineCodec() {
	auto legacyBytes = QByteArray();
	auto output = QDataStream(&legacyBytes, QIODevice::WriteOnly);
	output.setVersion(QDataStream::Qt_5_1);
	Tele::WriteKeptDeadline(output, 0);
	Check(legacyBytes.isEmpty(), "Legacy untimed entries keep their wire format");
	output << quint8(73);
	auto legacy = QDataStream(legacyBytes);
	auto deadline = qint32(-1);
	Check(Tele::ReadKeptDeadline(legacy, false, deadline) && !deadline, "Legacy entries have no deadline");
	auto next = quint8();
	legacy >> next;
	Check(next == 73 && legacy.status() == QDataStream::Ok, "Following legacy data stays intact");

	auto timedBytes = QByteArray();
	auto timed = QDataStream(&timedBytes, QIODevice::WriteOnly);
	timed.setVersion(QDataStream::Qt_5_1);
	Tele::WriteKeptDeadline(timed, kSent + kDay);
	Check(timedBytes.size() == sizeof(qint32), "Timed entry stores a single absolute deadline");
	auto truncated = QDataStream(timedBytes.chopped(1));
	Check(!Tele::ReadKeptDeadline(truncated, true, deadline), "Missing expiry bytes rejected");
	for (const auto invalid : { qint32(0), qint32(-1) }) {
		auto malformed = QByteArray();
		auto writer = QDataStream(&malformed, QIODevice::WriteOnly);
		writer << invalid;
		auto reader = QDataStream(malformed);
		Check(!Tele::ReadKeptDeadline(reader, true, deadline), "Nonpositive timed deadline rejected");
	}
	auto missingOwner = QDataStream(QByteArray(7, '\0'));
	Check(!Tele::ReadKeptJournalOwner(missingOwner, 0), "Truncated journal owner rejected");
}

}

int main() {
	try {
		TwoLiveSessions();
		ScopedMessageIds();
		PendingBounds();
		AccountDeadlines();
		RetentionAndMedia();
		DeadlineCodec();
	} catch (const std::exception &error) {
		std::fprintf(stderr, "%s\n", error.what());
		return 1;
	}
	return 0;
}
