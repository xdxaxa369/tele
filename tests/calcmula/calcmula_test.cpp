#include "tele/tele_calcmula_local.h"

#include <QtCore/QTextStream>

namespace {

struct Example {
	const char16_t *query;
	const char16_t *expected;
};

constexpr Example kCases[] = {
	{ u"0.1+0.2", u"0.3" },
	{ u"19.99*3", u"59.97" },
	{ u"(1/3)*3", u"1" },
	{ u"2+2*10", u"22" },
	{ u"-2^2", u"-4" },
	{ u"2^3^2", u"512" },
	{ u"2^64", u"18,446,744,073,709,551,616" },
	{ u"90 mins", u"1 h 30 min" },
	{ u"90 min in h", u"1.5 h" },
	{ u"2 h in seconds", u"7,200 s" },
	{ u"1 inch in cm", u"2.54 cm" },
	{ u"2.54 cm in inches", u"1 in" },
	{ u"32 °F in °C", u"0 °C" },
	{ u"0 °C in °F", u"32 °F" },
	{ u"1 gb in mb", u"1,000 MB" },
	{ u"1 gib in mib", u"1,024 MiB" },
	{ u"100 XTR", u"1.5 USD" },
	{ u"100 stars in usd", u"1.5 USD" },
	{ u"1.5 usd in stars", u"100 XTR" },
	{ u"$1.5 in stars", u"100 XTR" },
	{ u"0 usd in xtr", u"0 XTR" },
	{ u"1/0", u"" },
	{ u"2^9999999", u"" },
	{ u"(1+2", u"" },
	{ u"2 cm in seconds", u"" },
	{ u"100 USD", u"" },
	{ u"1 USD in EUR", u"" },
	{ u"100 XTR in RUB", u"" },
	{ u"100 stars in EUR", u"" },
};

bool Check(const QString &query, const QString &expected) {
	const auto actual = Tele::LocalCalcmulaResult(query);
	if (actual == expected) {
		return true;
	}
	QTextStream(stderr) << query << " returned [" << actual
		<< "], expected [" << expected << "]\n";
	return false;
}

}

int main() {
	auto failures = 0;
	for (const auto &example : kCases) {
		if (!Check(QString::fromUtf16(example.query), QString::fromUtf16(example.expected))) {
			++failures;
		}
	}
	if (!Check(QString(1025, QChar(u'9')), {})) {
		++failures;
	}
	return failures ? 1 : 0;
}
