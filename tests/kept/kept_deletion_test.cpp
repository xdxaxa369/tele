#include "tele/tele_kept_expiry.h"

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

void SaveFixture(
		const QString &path,
		quint64 owner,
		qint32 deadline,
		const QByteArray &text) {
	auto file = QFile(path);
	Check(file.open(QIODevice::WriteOnly), "Create account fixture");
	auto output = QDataStream(&file);
	output.setVersion(QDataStream::Qt_5_1);
	output << owner << kPeer << kMessage;
	Tele::WriteKeptDeadline(output, deadline);
	output << text;
	Check(output.status() == QDataStream::Ok && file.flush(), "Persist fixture");
}

std::optional<QByteArray> RestoreFixture(
		const QString &path,
		quint64 owner,
		qint32 now) {
	auto file = QFile(path);
	Check(file.open(QIODevice::ReadOnly), "Reopen account fixture");
	auto input = QDataStream(&file);
	input.setVersion(QDataStream::Qt_5_1);
	if (!Tele::ReadKeptJournalOwner(input, owner)) {
		return std::nullopt;
	}
	auto peer = quint64();
	auto message = qint64();
	input >> peer >> message;
	Check(peer == kPeer && message == kMessage, "Both accounts use the same chat and message IDs");
	auto deadline = qint32();
	Check(Tele::ReadKeptDeadline(input, true, deadline), "Restore timed deadline");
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
	Check(Tele::CanKeepDeletedUntil(deadlineA, manualDeletion, false), "Manual deletion before one day");
	Check(Tele::CanKeepDeletedUntil(deadlineB, manualDeletion, false), "Other account's manual deletion");
	Check(!Tele::CanKeepDeletedUntil(deadlineA, deadlineA, false), "Natural expiry at the original deadline");
	Check(!Tele::CanKeepDeletedUntil(deadlineA, deadlineA + 1, false), "No late resurrection");
	Check(!Tele::CanKeepDeletedUntil(deadlineA, manualDeletion, true), "Timed self-destruct media excluded");
	Check(!Tele::CanKeepDeletedUntil(0, manualDeletion, true), "Unopened self-destruct media excluded");
	Check(Tele::CanKeepDeletedUntil(0, deadlineA, false), "Ordinary untimed deletion retained");

	auto directory = QTemporaryDir();
	Check(directory.isValid(), "Create isolated fixture directory");
	const auto first = directory.filePath("first");
	const auto second = directory.filePath("second");
	SaveFixture(first, ownerA, deadlineA, "first account");
	SaveFixture(second, ownerB, deadlineB, "second account");
	Check(!RestoreFixture(first, ownerB, manualDeletion), "Other account cannot restore first journal");
	Check(!RestoreFixture(second, ownerA, manualDeletion), "Other account cannot restore second journal");
	Check(RestoreFixture(first, ownerA, deadlineA - 1) == QByteArray("first account"), "First copy before expiry");
	Check(RestoreFixture(second, ownerB, deadlineA - 1) == QByteArray("second account"), "Second copy before expiry");
	Check(!RestoreFixture(first, ownerA, deadlineA), "Expired first copy cannot be restored");
	Check(RestoreFixture(second, ownerB, deadlineA) == QByteArray("second account"), "First expiry leaves second account intact");
	Check(!RestoreFixture(second, ownerB, deadlineB), "Second copy expires on its own schedule");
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
		AccountDeadlines();
		DeadlineCodec();
	} catch (const std::exception &error) {
		std::fprintf(stderr, "%s\n", error.what());
		return 1;
	}
	return 0;
}
