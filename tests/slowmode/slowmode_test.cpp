#include "tele/tele_slowmode.h"

#include <cstdio>
#include <limits>

namespace {

bool Check(bool ok, const char *name) {
	if (!ok) std::fprintf(stderr, "%s\n", name);
	return ok;
}

}

int main() {
	constexpr auto interval = 30;
	constexpr auto started = 1000;
	const auto secondsLeft = [](int confirmed, std::int64_t until, int now) {
		const auto last = Tele::SlowmodeLastMessage(confirmed, until, interval, now);
		return last ? std::max(interval - (now - last), 0) : 0;
	};
	auto until = Tele::SlowmodeWaitUntil(started, 8);
	auto ok = Check(secondsLeft(0, until, started) == 8, "initial remaining time");
	ok &= Check(secondsLeft(0, until, 1007) == 1, "one second to expiry");
	ok &= Check(secondsLeft(0, until, 1008) == 0, "exact expiry");
	ok &= Check(secondsLeft(0, until, 1009) == 0, "after expiry");
	ok &= Check(secondsLeft(0, Tele::SlowmodeWaitUntil(started, 0), started) == 0, "zero wait");
	until = Tele::SlowmodeWaitUntil(started, 30);
	ok &= Check(secondsLeft(0, until, 1001) == 29, "earlier longer estimate");
	until = Tele::SlowmodeWaitUntil(1001, 8);
	ok &= Check(secondsLeft(0, until, 1001) == 8, "correct a stale estimate");
	ok &= Check(secondsLeft(1000, until, 1001) == 29, "preserve a newer confirmed send");
	ok &= Check(secondsLeft(1000, 0, 1001) == 29, "empty server snapshot after a confirmed send");
	constexpr auto latest = std::numeric_limits<int>::max() - 2;
	ok &= Check(secondsLeft(0, Tele::SlowmodeWaitUntil(latest, 8), latest) == 8, "wide deadline");
	return ok ? 0 : 1;
}
