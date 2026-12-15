#include "tele/tele_sealed_isolation.h"
#include "tele/tele_sealed_validate.h"

#ifdef SEALED_TEST_PNG_DECODER
#include "tele/tele_sealed_png.h"
#endif

namespace Tele {

bool CheckSealedText(const QByteArray &bytes, bool rich) {
	return ValidateSealedTextBytes({ bytes.constData(), size_t(bytes.size()) }, rich);
}

QImage ReadSealedPixels(const QByteArray &png, QSize size) {
#ifdef SEALED_TEST_PNG_DECODER
	const auto pixels = DecodeSealedPng({ png.constData(), size_t(png.size()) });
	if (pixels.empty() || qint64(pixels.size()) != qint64(size.width()) * size.height() * 4) {
		return {};
	}
	const auto image = QImage(pixels.data(), size.width(), size.height(), QImage::Format_RGBA8888);
#else
	const auto image = QImage::fromData(png, "PNG");
#endif
	return image.size() == size ? image.convertToFormat(QImage::Format_ARGB32) : QImage();
}

}
