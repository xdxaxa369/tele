#include "tele/tele_sealed_search_lifetime.h"

#include <QtCore/QCoreApplication>
#include <QtCore/QObject>
#include <QtCore/QPointer>

#include <functional>
#include <iostream>
#include <memory>

namespace {

int Failed = 0;

void Check(bool condition, const char *name) {
	if (!condition) {
		++Failed;
		std::cerr << name << '\n';
	}
}

struct Search;

struct Button final : QObject {
	using QObject::QObject;

	~Button() override {
		Check(search.expired(), "button outlives search state");
	}

	std::weak_ptr<Search> search;
	std::function<void()> clicked;
};

struct Search {
	QPointer<Button> bottom;
};

struct Dialog final : QObject {
	explicit Dialog(int &clicks) {
		search->bottom = new Button(this);
		search->bottom->search = search;
		search->bottom->clicked = Tele::WeakSearchCallback(search, [&clicks](
				const std::shared_ptr<Search> &current) {
			Check(current && current->bottom, "live click has a button");
			++clicks;
		});
	}

	std::shared_ptr<Search> search = std::make_shared<Search>();
};

void TestClose(bool releaseFirst) {
	auto clicks = 0;
	auto dialog = std::make_unique<Dialog>(clicks);
	const auto search = std::weak_ptr<Search>(dialog->search);
	const auto button = dialog->search->bottom;
	const auto late = button->clicked;
	auto destroyed = 0;
	QObject::connect(button.data(), &QObject::destroyed, [&] { ++destroyed; });
	button->clicked();
	Check(clicks == 1, "live button handles a click once");
	if (releaseFirst) {
		dialog->search.reset();
		Check(search.expired(), "callbacks do not retain search state");
		Check(!button.isNull(), "parent still owns button");
		if (button) button->clicked();
		Check(clicks == 1, "click after state release ignored");
	}
	dialog.reset();
	Check(search.expired(), "dialog teardown releases search state");
	Check(button.isNull() && destroyed == 1, "parent deletes button once");
	late();
	Check(clicks == 1, "callback after dialog close ignored");
}

}

int main(int argc, char **argv) {
	QCoreApplication application(argc, argv);
	auto clicks = 0;
	auto other = Dialog(clicks);
	for (auto i = 0; i != 128; ++i) {
		TestClose(false);
		TestClose(true);
		other.search->bottom->clicked();
		Check(clicks == i + 1, "closing one dialog leaves another active");
	}
	return Failed ? 1 : 0;
}
