#pragma once

#include "history/history_item_components.h"

#include <type_traits>

struct TestMedia {
	int ttl = 0;

	int ttlSeconds() const { return ttl; }
};

struct HistoryItem {
	const TestMedia *attachment = nullptr;
	const HistoryServiceSelfDestruct *selfDestruct = nullptr;

	const TestMedia *media() const { return attachment; }

	template <typename Component>
	const Component *Get() const {
		static_assert(std::is_same_v<Component, HistoryServiceSelfDestruct>);
		return selfDestruct;
	}
};
