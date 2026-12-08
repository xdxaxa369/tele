#pragma once

#include <QtCore/QString>
#include <QtCore/QVector>

struct TextWithTags {
	struct Tag {
		int offset;
		int length;
		QString id;
	};
	QString text;
	QVector<Tag> tags;
};
