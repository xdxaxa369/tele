#include "tele/tele_sealed_transport.h"

#include <array>
#include <cstdio>
#include <cstdlib>
#include <utility>
#include <vector>

namespace {

int Checks = 0;

void Require(bool result, const char *name) {
	++Checks;
	if (!result) {
		std::fprintf(stderr, "Failed: %s\n", name);
		std::exit(1);
	}
}

std::array<mtpPrime, 6> CanonicalVector(qsizetype length) {
	return { 0x1cb5c415, 1, mtpPrime(0xf1ccaaacU), 1, 0, mtpPrime(length) };
}

template <typename Words>
bool Accepts(const Words &words, qsizetype length) {
	return Tele::IsSealedTransportEntities(words.data(), words.data() + words.size(), length);
}

void CheckTransport(const QString &token) {
	const auto tagged = Tele::SealedTransportText(token);
	Require(tagged.text == token, "transport preserves ciphertext exactly");
	Require(Tele::IsSealedTransportText(tagged), "native tag is accepted");
	Require(tagged.tags.size() == 1 && tagged.tags[0].offset == 0
		&& tagged.tags[0].length == token.size() && tagged.tags[0].id == QStringLiteral(">^"),
		"one collapsed quote spans the complete UTF-16 string");

	auto changed = tagged;
	changed.tags.clear();
	Require(!Tele::IsSealedTransportText(changed), "missing quote is rejected");
	changed = tagged;
	changed.tags.push_back(tagged.tags.front());
	Require(!Tele::IsSealedTransportText(changed), "extra entity is rejected");
	for (const auto &id : { QStringLiteral(">"), QStringLiteral("**"), QStringLiteral(">^ **") }) {
		changed = tagged;
		changed.tags.front().id = id;
		Require(!Tele::IsSealedTransportText(changed), "expanded, foreign or compound tag is rejected");
	}
	changed = tagged;
	changed.tags.front().offset = 1;
	Require(!Tele::IsSealedTransportText(changed), "partial-span offset is rejected");
	changed = tagged;
	--changed.tags.front().length;
	Require(!Tele::IsSealedTransportText(changed), "short tag is rejected");
	changed = tagged;
	++changed.tags.front().length;
	Require(!Tele::IsSealedTransportText(changed), "overlong tag is rejected");

	const auto length = token.size();
	const auto frame = CanonicalVector(length);
	Require(Accepts(frame, length), "canonical boxed TL vector is accepted");
	for (auto size = std::size_t(0); size != frame.size(); ++size) {
		Require(!Tele::IsSealedTransportEntities(frame.data(), frame.data() + size, length),
			"every truncated wire vector is rejected");
	}
	for (const auto &[index, value] : std::array<std::pair<int, mtpPrime>, 10>{{
		{ 0, 0 }, { 1, 0 }, { 1, 2 }, { 2, mtpPrime(0xbd610bc9U) }, { 3, 0 },
		{ 3, 3 }, { 4, -1 }, { 4, 1 }, { 5, mtpPrime(length - 1) }, { 5, mtpPrime(length + 1) },
	}}) {
		auto words = frame;
		words[index] = value;
		Require(!Accepts(words, length), "wrong constructor, count, flags, offset or length is rejected");
	}
	auto extra = std::vector<mtpPrime>(frame.begin(), frame.end());
	extra.push_back(0);
	Require(!Accepts(extra, length), "trailing wire words are rejected");
}

}

int main() {
	CheckTransport(QStringLiteral("tele-sealed:v1:") + QString(3140, u'A'));
	CheckTransport(QStringLiteral("tele-sealed:v2:") + QString(3187, u'B'));
	CheckTransport(QStringLiteral("A"));
	CheckTransport(QString(4096, u'C'));
	CheckTransport(QString::fromUtf8("A\xf0\x9f\x94\x92"));
	for (const auto &invalid : { QString(), QString(4097, u'D') }) {
		const auto tagged = Tele::SealedTransportText(invalid);
		Require(tagged.text.isEmpty() && tagged.tags.empty(), "invalid length creates no tagged send");
		Require(!Tele::IsSealedTransportText({ invalid, { { 0, int(invalid.size()), QStringLiteral(">^") } } }),
			"adding a full-span tag cannot authorize an invalid length");
		Require(!Accepts(CanonicalVector(invalid.size()), invalid.size()), "wire check also rejects invalid length");
	}
	Require(!Accepts(CanonicalVector(-1), -1), "negative wire length rejected");
	std::printf("%d sealed transport tag and TL frame checks passed.\n", Checks);
}
