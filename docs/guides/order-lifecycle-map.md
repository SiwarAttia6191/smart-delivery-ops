# Order lifecycle execution map — call graph and test tours

*Issue #385, generated 2026-12-21 with the stdlib fallback for Testoor's Python flow.*

This is the first Testoor-style slice map: every function in the order-lifecycle path is a node, every static call is an edge, and each test's run is a tour through those nodes. It follows the Python flow recorded in [testoor.md](testoor.md) — an AST call-graph printer, a runtime watcher, and a manifest — implemented in `scripts/execution_map.py` because the Zig-built `testoor` binary is not installed locally.

## Regenerate

```bash
.venv/Scripts/python.exe scripts/execution_map.py \
    --out docs/guides/assets/order-lifecycle.graph.json \
    --mermaid docs/guides/assets/order-lifecycle.graph.mmd \
    --changed domain.services.order_service.create_order
```

The full graph is [assets/order-lifecycle.graph.mmd](assets/order-lifecycle.graph.mmd); the machine-readable record (nodes, edges, every tour, the impact query) is [assets/order-lifecycle.graph.json](assets/order-lifecycle.graph.json).

## Slice and summary

**Source files:** `apps/api/routes/orders.py` plus the domain services and rules it reaches (`order_service`, `pricing_service`, `promotion_service`, `geocoder`, `route_service`, `driver_matching_service`, `demand_service`, `eta_service`, `eta_model_service`, `tenant_service`, `driver_event_service`, `fuel_service`, `fuel_adapters`, `geo`, `pricing_rules`, `driver_rules`).

**Tests:** 159 tests run across 16 test files; **140** entered at least one slice function. **83 nodes**, **76 edges**, **73 visited**, **10 unvisited**.

## Call graph (focused on order creation)

Nodes are functions; edges are static calls. Green = visited by at least one tour; dashed grey = no selected test visited it. The diagram is the create-order neighborhood of the full graph.

```mermaid
flowchart LR
  subgraph apps_api_routes_orders["apps.api.routes.orders"]
    n0["create_order"]
  end
  subgraph domain_rules_geo["domain.rules.geo"]
    n1["build_provider"]
    n2["get_distance_provider"]
    n3["get_shadow_provider"]
    n4["haversine_km"]
    n5["resolve_distance"]
  end
  subgraph domain_rules_pricing_rules["domain.rules.pricing_rules"]
    n6["compute_price"]
    n7["surge_multiplier"]
  end
  subgraph domain_services_demand_service["domain.services.demand_service"]
    n8["derive_demand_ratio"]
  end
  subgraph domain_services_eta_model_service["domain.services.eta_model_service"]
    n9["_registry_version"]
    n10["build_features"]
    n11["estimate_eta_minutes"]
    n12["is_serving"]
    n13["load_from_registry"]
    n14["refresh_if_stale"]
  end
  subgraph domain_services_eta_service["domain.services.eta_service"]
    n15["estimate_eta_minutes"]
  end
  subgraph domain_services_geocoder["domain.services.geocoder"]
    n16["_cache_key"]
    n17["_forward"]
    n18["_http_json"]
    n19["_identity_tokens"]
    n20["_requested_house_number"]
    n21["_reverse"]
    n22["_snap"]
    n23["_streets_match"]
    n24["_verify"]
    n25["_worst"]
    n26["geocode"]
  end
  subgraph domain_services_order_service["domain.services.order_service"]
    n27["_event"]
    n28["create_order"]
  end
  subgraph domain_services_pricing_service["domain.services.pricing_service"]
    n29["quote_delivery"]
  end
  subgraph domain_services_promotion_service["domain.services.promotion_service"]
    n30["_expired"]
    n31["active_coupon"]
    n32["apply_discount"]
  end
  subgraph domain_services_route_service["domain.services.route_service"]
    n33["_endpoint_gaps_m"]
    n34["_fetch_geometry"]
    n35["_rounded"]
    n36["capture_for_order"]
  end
  subgraph domain_services_tenant_service["domain.services.tenant_service"]
    n37["context_tenant_id"]
    n38["default_id"]
    n39["effective_settings"]
    n40["resolve_default"]
    n41["stamp_payload"]
  end
  n0 --> n28
  n2 --> n1
  n3 --> n1
  n5 --> n2
  n5 --> n3
  n6 --> n7
  n11 --> n10
  n11 --> n14
  n14 --> n9
  n14 --> n13
  n17 --> n18
  n21 --> n18
  n23 --> n19
  n24 --> n20
  n24 --> n21
  n24 --> n22
  n24 --> n23
  n24 --> n25
  n26 --> n16
  n26 --> n17
  n26 --> n24
  n27 --> n41
  n28 --> n8
  n28 --> n11
  n28 --> n12
  n28 --> n15
  n28 --> n26
  n28 --> n27
  n28 --> n29
  n28 --> n31
  n28 --> n32
  n28 --> n36
  n28 --> n37
  n28 --> n39
  n29 --> n5
  n29 --> n6
  n31 --> n30
  n31 --> n37
  n33 --> n4
  n36 --> n4
  n36 --> n33
  n36 --> n34
  n36 --> n35
  n37 --> n38
  n38 --> n40
  n39 --> n37
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 visited;
  class n1 visited;
  class n2 visited;
  class n3 visited;
  class n4 visited;
  class n5 visited;
  class n6 visited;
  class n7 visited;
  class n8 visited;
  class n9 unvisited;
  class n10 visited;
  class n11 visited;
  class n12 visited;
  class n13 unvisited;
  class n14 visited;
  class n15 visited;
  class n16 visited;
  class n17 visited;
  class n18 visited;
  class n19 visited;
  class n20 visited;
  class n21 unvisited;
  class n22 unvisited;
  class n23 visited;
  class n24 visited;
  class n25 visited;
  class n26 visited;
  class n27 visited;
  class n28 visited;
  class n29 visited;
  class n30 visited;
  class n31 visited;
  class n32 visited;
  class n33 visited;
  class n34 unvisited;
  class n35 visited;
  class n36 visited;
  class n37 visited;
  class n38 visited;
  class n39 visited;
  class n40 visited;
  class n41 visited;
```

### The path in words

1. `apps.api.routes.orders.create_order` is the HTTP handler; it enforces customer self-ordering and delegates to `order_service.create_order`.
2. `order_service.create_order` resolves the address through `geocoder.geocode` (when typed), derives `demand_ratio` through `demand_service`, prices through `pricing_service.quote_delivery` → `geo.resolve_distance` → `pricing_rules.compute_price` / `surge_multiplier`, and applies coupons through `promotion_service`.
3. ETA is chosen between the ML service (`eta_model_service.estimate_eta_minutes`, guarded by `is_serving`) and the heuristic (`eta_service.estimate_eta_minutes`).
4. `_event(...)` writes the outbox row (`OrderEvent`) that the relay later publishes; `route_service.capture_for_order` captures OSRM geometry best-effort after commit.
5. `assign_driver` and `transition` reuse `_get_order`, `_event`, `_free_driver`, `driver_matching_service.find_nearest_driver` and `driver_event_service.record_availability_change`.

## Unvisited functions

| Function | Why no test visited it |
|---|---|
| `driver_rules.assert_valid_vehicle` | No caller anywhere in the repo — dead/unwired helper; the matching service checks vehicles through `is_eligible` instead. |
| `geo.DistanceProvider.distance_km` | Abstract base method on the provider protocol; the concrete providers (`HaversineProvider`, `OsrmProvider`, `CircuityAdjustedProvider`) override it and are visited. |
| `pricing_rules.PriceBreakdown.as_dict` | Only called by `Quote.as_dict`, which has no caller on the tested paths — unreferenced serialization helper. |
| `eta_model_service._registry_version` | Registry lookup; tests run with the registry source off and monkeypatch the loader, so the real MLflow call is never made. |
| `eta_model_service.load_from_registry` | Real registry/artifact load; monkeypatched in `tests/unit/test_hardening_76.py` and skipped unless `ETA_MODEL_SOURCE=registry`. |
| `geocoder._reverse` | Autouse fixture `_no_geocode_witnesses` in `tests/conftest.py` replaces both witnesses with stubs — the real network call is deliberately never executed in tests. |
| `geocoder._snap` | Same autouse fixture — the OSRM `/nearest` witness is stubbed in tests. |
| `order_service.driver_distance_snapshot` | No caller or test reference in the repo — unused helper. |
| `pricing_service.Quote.as_dict` | No caller on the tested paths (see `PriceBreakdown.as_dict`). |
| `route_service._fetch_geometry` | Autouse `_no_route_capture` fixture in `tests/conftest.py` stubs the OSRM HTTP fetch; route tests inject their own fakes. |

Two of the unvisited helpers (`assert_valid_vehicle`, `driver_distance_snapshot`) have **no callers at all** — the map surfaces dead code as well as gaps. Three are **deliberately hermetic** (the geocoder witnesses and OSRM fetch are stubbed by `tests/conftest.py`), which is why runtime tours alone cannot prove them: those paths need their own direct unit tests or a live-stack check.

## Representative tours

| Test | Nodes visited | Tour (short names) |
|---|---|---|
| `tests/integration/test_api_orders.py::TestOrderFlow::test_quote_then_create_assign_deliver` | 32 | `orders.assign_driver`, `orders.create_order`, `orders.update_status`, `driver_rules.is_eligible`, `geo.HaversineProvider.distance_km`, `geo.build_provider`, `geo.get_distance_provider`, `geo.get_shadow_provider`, `geo.haversine_km`, `geo.resolve_distance`, `pricing_rules.compute_price`, `pricing_rules.surge_multiplier`, `demand_service.derive_demand_ratio`, `driver_event_service.record_availability_change`, `driver_matching_service.find_nearest_driver`, `eta_model_service.is_serving`, `eta_service.estimate_eta_minutes`, `fuel_service._compute`, `fuel_service.estimate`, `fuel_service.nearest_station_price`, `order_service._event`, `order_service._free_driver`, `order_service._get_order`, `order_service.assign_driver`, `order_service.create_order`, `order_service.transition`, `pricing_service.quote_delivery`, `route_service._rounded`, `route_service.capture_for_order`, `tenant_service.context_tenant_id`, `tenant_service.effective_settings`, `tenant_service.stamp_payload` |
| `tests/unit/test_order_lifecycle.py::TestCreateOrder::test_create_pending_order_with_quote` | 21 | `geo.HaversineProvider.distance_km`, `geo.build_provider`, `geo.get_distance_provider`, `geo.get_shadow_provider`, `geo.haversine_km`, `geo.resolve_distance`, `pricing_rules.compute_price`, `pricing_rules.surge_multiplier`, `demand_service.derive_demand_ratio`, `eta_model_service.is_serving`, `eta_service.estimate_eta_minutes`, `order_service._event`, `order_service.create_order`, `pricing_service.quote_delivery`, `route_service._rounded`, `route_service.capture_for_order`, `tenant_service.context_tenant_id`, `tenant_service.default_id`, `tenant_service.effective_settings`, `tenant_service.resolve_default`, `tenant_service.stamp_payload` |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_full_happy_path` | 28 | `driver_rules.is_eligible`, `geo.HaversineProvider.distance_km`, `geo.build_provider`, `geo.get_distance_provider`, `geo.get_shadow_provider`, `geo.haversine_km`, `geo.resolve_distance`, `pricing_rules.compute_price`, `pricing_rules.surge_multiplier`, `demand_service.derive_demand_ratio`, `driver_event_service.record_availability_change`, `driver_matching_service.find_nearest_driver`, `eta_model_service.is_serving`, `eta_service.estimate_eta_minutes`, `order_service._event`, `order_service._free_driver`, `order_service._get_order`, `order_service.assign_driver`, `order_service.create_order`, `order_service.transition`, `pricing_service.quote_delivery`, `route_service._rounded`, `route_service.capture_for_order`, `tenant_service.context_tenant_id`, `tenant_service.default_id`, `tenant_service.effective_settings`, `tenant_service.resolve_default`, `tenant_service.stamp_payload` |

<details>
<summary>All 140 test tours (tests that entered the slice)</summary>

| Test | Nodes | Tour |
|---|---|---|
| `tests/integration/test_api_auth.py::TestOpenReads::test_gets_stay_open_without_token` | 2 | orders.list_orders, order_service.list_orders |
| `tests/integration/test_api_auth.py::TestOpenReads::test_quote_is_open_despite_being_a_post` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default |
| `tests/integration/test_api_auth.py::TestWriteWall::test_ops_role_can_create_and_advance_orders` | 26 | orders.assign_driver, orders.create_order, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.assign_driver, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_fuel.py::TestFuelActuals::test_bicycle_burns_zero_honestly` | 2 | fuel_service._compute, fuel_service.actual |
| `tests/integration/test_api_fuel.py::TestFuelActuals::test_motorcycle_actual` | 2 | fuel_service._compute, fuel_service.actual |
| `tests/integration/test_api_fuel.py::TestFuelEstimate::test_estimate_is_absent_when_the_manifest_declares_no_fuel` | 2 | fuel_service._compute, fuel_service.estimate |
| `tests/integration/test_api_fuel.py::TestFuelEstimate::test_quote_carries_the_fuel_estimate` | 14 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.effective_settings |
| `tests/integration/test_api_fuel.py::TestNearestStationPrice::test_quote_falls_back_to_the_manifest_without_cached_stations` | 14 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.effective_settings |
| `tests/integration/test_api_fuel.py::TestNearestStationPrice::test_quote_uses_the_nearest_cached_station` | 14 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.effective_settings |
| `tests/integration/test_api_fuel.py::TestSnapshotFuel::test_snapshot_sums_the_actual_burn` | 32 | orders.assign_driver, orders.create_order, orders.list_orders, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, fuel_service._compute, fuel_service.actual, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.list_orders, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_loyalty.py::test_accrual_on_delivery_only` | 28 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_loyalty.py::test_cancelled_order_accrues_nothing` | 24 | orders.create_order, orders.update_status, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_loyalty.py::test_points_coupon_redeems_and_debits` | 31 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_loyalty.py::test_unaffordable_points_coupon_is_rejected_without_side_effects` | 20 | orders.create_order, orders.list_orders, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, order_service.create_order, order_service.list_orders, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestAddressSeam::test_pinned_dropoff_accepts_address_and_coordinates` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestAddressSeam::test_quote_and_order_by_address_share_one_geocode` | 33 | orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst, geocoder.geocode, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestAddressSeam::test_unresolvable_address_maps_to_422` | 7 | driver_event_service.record_availability_change, geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder.geocode, tenant_service.context_tenant_id, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestAnalytics::test_summary_reflects_delivered_order` | 29 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestDriverEvents::test_registration_and_heartbeat_record_availability_changes` | 7 | geo.haversine_km, driver_event_service._last_evented_position, driver_event_service._last_location_update_position, driver_event_service.record_availability_change, driver_event_service.record_location_update, tenant_service.context_tenant_id, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_assign_without_drivers_conflict` | 24 | orders.assign_driver, orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.assign_driver, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_assigned_status_via_endpoint_is_rejected` | 21 | orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_eta_heuristic_fallback_gauge_zero` | 22 | orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_model_service.reset_state, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_eta_model_serving_and_gauge` | 23 | orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.build_features, eta_model_service.estimate_eta_minutes, eta_model_service.is_serving, eta_model_service.refresh_if_stale, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_invalid_transition_conflict` | 24 | orders.create_order, orders.update_status, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_order_not_found` | 3 | orders.get_order, order_service._get_order, order_service.get_order |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_order_route_endpoint_serves_captured_geometry` | 24 | orders.create_order, orders.get_order_route, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._endpoint_gaps_m, route_service._rounded, route_service.capture_for_order, route_service.geojson_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_order_route_unknown_order_404` | 1 | orders.get_order_route |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_order_route_without_geometry_404` | 23 | orders.create_order, orders.get_order_route, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, route_service.geojson_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_quote_then_create_assign_deliver` | 32 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOrderFlow::test_quote_without_forecasts_derives_neutral_ratio` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOutboxMetrics::test_metrics_calculate_age_from_driver_relay` | 4 | driver_event_service.record_availability_change, eta_model_service.is_serving, tenant_service.context_tenant_id, tenant_service.stamp_payload |
| `tests/integration/test_api_orders.py::TestOutboxMetrics::test_metrics_include_driver_backlog_and_quarantine` | 4 | driver_event_service.record_availability_change, eta_model_service.is_serving, tenant_service.context_tenant_id, tenant_service.stamp_payload |
| `tests/integration/test_api_priority.py::test_normal_order_ignores_the_bias` | 25 | orders.assign_driver, orders.create_order, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.assign_driver, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_priority.py::test_priority_rides_order_and_event` | 19 | orders.create_order, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_priority.py::test_urgent_dispatch_favors_the_faster_vehicle` | 28 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_promotions.py::TestCouponManagement::test_create_normalizes_and_lists` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_promotions.py::TestCouponManagement::test_deactivate_then_404_on_unknown` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_promotions.py::TestCouponManagement::test_duplicate_code_is_409` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_promotions.py::TestQuoteDiscounts::test_amount_discount_is_capped_at_the_fee` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, tenant_service.context_tenant_id, tenant_service.effective_settings |
| `tests/integration/test_api_promotions.py::TestQuoteDiscounts::test_percent_line_is_auditable` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, tenant_service.context_tenant_id, tenant_service.effective_settings |
| `tests/integration/test_api_promotions.py::TestQuoteDiscounts::test_quote_never_ticks_the_redemption_counter` | 19 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default |
| `tests/integration/test_api_promotions.py::TestQuoteDiscounts::test_rejections_are_one_uniform_422` | 15 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default |
| `tests/integration/test_api_promotions.py::TestTenantScope::test_cross_tenant_code_is_invalid_and_invisible` | 15 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, pricing_service.quote_delivery, promotion_service.active_coupon, tenant_service.by_slug, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default |
| `tests/integration/test_api_promotions.py::TestTenantScope::test_same_code_two_tenants_two_values` | 20 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, promotion_service._expired, promotion_service.active_coupon, promotion_service.apply_discount, tenant_service.by_slug, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default |
| `tests/integration/test_api_reviews.py::TestQrCode::test_qr_endpoint_is_tenant_scoped` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_reviews.py::TestQrCode::test_qr_endpoint_renders_svg` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_reviews.py::TestQrCode::test_qr_rejects_non_http_targets` | 1 | tenant_service.context_tenant_id |
| `tests/integration/test_api_reviews.py::test_cross_tenant_review_is_the_uniform_404` | 29 | orders.assign_driver, orders.create_order, orders.review_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_reviews.py::test_lifecycle_guard_and_one_review_per_order` | 29 | orders.assign_driver, orders.create_order, orders.review_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_reviews.py::test_rating_average_goes_live_in_the_sales_snapshot` | 31 | orders.assign_driver, orders.create_order, orders.review_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, fuel_service._compute, fuel_service.actual, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_reviews.py::test_rating_bounds_are_enforced` | 28 | orders.assign_driver, orders.create_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_api_reviews.py::test_restaurant_reviews_listing_and_average` | 29 | orders.assign_driver, orders.create_order, orders.review_order, orders.update_status, driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.effective_settings, tenant_service.stamp_payload |
| `tests/integration/test_geocode_precision.py::test_abstains_when_a_witness_names_nothing` | 2 | geocoder._identity_tokens, geocoder._streets_match |
| `tests/integration/test_geocode_precision.py::test_address_only_still_geocodes_and_verifies` | 21 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/integration/test_geocode_precision.py::test_geocode_caches_the_verdict` | 7 | geocoder._cache_key, geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst, geocoder.geocode |
| `tests/integration/test_geocode_precision.py::test_identity_tokens_strip_the_generic` | 1 | geocoder._identity_tokens |
| `tests/integration/test_geocode_precision.py::test_number_mismatch_is_the_lesser_offense` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_off_network_overrides_names` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_offline_witnesses_verdict_unverified_not_a_lie` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_ok_when_both_witnesses_agree` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_pinned_dropoff_never_calls_the_geocoder` | 21 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/integration/test_geocode_precision.py::test_reverse_decides_only_when_the_snap_abstains` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_same_street_matches_across_article_noise` | 2 | geocoder._identity_tokens, geocoder._streets_match |
| `tests/integration/test_geocode_precision.py::test_snap_outranks_an_agreeing_reverse` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_street_mismatch_the_valverde_signature` | 5 | geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst |
| `tests/integration/test_geocode_precision.py::test_the_parallel_street_does_not_match` | 2 | geocoder._identity_tokens, geocoder._streets_match |
| `tests/integration/test_tenancy_api.py::TestPerTenantPricing::test_config_roundtrip_and_effect_on_quotes` | 17 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, fuel_service._compute, fuel_service.estimate, fuel_service.nearest_station_price, pricing_service.quote_delivery, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.set_overrides |
| `tests/integration/test_tenancy_api.py::TestTenantOnboarding::test_admin_onboards_a_second_tenant` | 1 | tenant_service.by_slug |
| `tests/integration/test_tenancy_api.py::TestTenantOnboarding::test_duplicate_slug_is_409` | 1 | tenant_service.by_slug |
| `tests/integration/test_tenancy_api.py::TestTokenTenantBinding::test_write_is_stamped_with_the_callers_tenant` | 1 | tenant_service.context_tenant_id |
| `tests/unit/test_demand_service.py::test_cancelled_orders_do_not_count` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_hour_just_started_is_neutral` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_no_forecast_is_neutral` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_orders_outside_hour_or_zone_are_ignored` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_ratio_is_capped_and_floored` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_ratio_scales_with_elapsed_hour` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_demand_service.py::test_zero_forecast_is_neutral` | 1 | demand_service.derive_demand_ratio |
| `tests/unit/test_driver_location_updates.py::test_large_move_emits_event` | 5 | geo.haversine_km, driver_event_service._last_evented_position, driver_event_service._last_location_update_position, driver_event_service.record_location_update, tenant_service.stamp_payload |
| `tests/unit/test_driver_location_updates.py::test_offline_move_carries_available_false` | 5 | geo.haversine_km, driver_event_service._last_evented_position, driver_event_service._last_location_update_position, driver_event_service.record_location_update, tenant_service.stamp_payload |
| `tests/unit/test_driver_location_updates.py::test_repeated_pings_emit_only_when_moving_again` | 5 | geo.haversine_km, driver_event_service._last_evented_position, driver_event_service._last_location_update_position, driver_event_service.record_location_update, tenant_service.stamp_payload |
| `tests/unit/test_driver_location_updates.py::test_small_move_does_not_emit` | 4 | geo.haversine_km, driver_event_service._last_evented_position, driver_event_service._last_location_update_position, driver_event_service.record_location_update |
| `tests/unit/test_driver_location_updates.py::test_sweep_forces_silent_driver_offline` | 3 | driver_event_service.record_availability_change, driver_event_service.sweep_stale_drivers, tenant_service.stamp_payload |
| `tests/unit/test_driver_location_updates.py::test_sweep_spares_fresh_and_offline_drivers` | 1 | driver_event_service.sweep_stale_drivers |
| `tests/unit/test_eta_model_service.py::test_build_features_matches_benchmark_convention` | 1 | eta_model_service.build_features |
| `tests/unit/test_eta_model_service.py::test_heuristic_champion_unchanged` | 1 | eta_service.estimate_eta_minutes |
| `tests/unit/test_eta_model_service.py::test_loaded_model_returns_rounded_eta` | 4 | eta_model_service.build_features, eta_model_service.estimate_eta_minutes, eta_model_service.refresh_if_stale, eta_model_service.reset_state |
| `tests/unit/test_eta_model_service.py::test_not_loaded_returns_none` | 4 | eta_model_service.estimate_eta_minutes, eta_model_service.is_serving, eta_model_service.refresh_if_stale, eta_model_service.reset_state |
| `tests/unit/test_eta_model_service.py::test_prediction_failure_falls_back_to_none` | 4 | eta_model_service.build_features, eta_model_service.estimate_eta_minutes, eta_model_service.refresh_if_stale, eta_model_service.reset_state |
| `tests/unit/test_fuel_adapters.py::test_france_adapter_parses_the_real_shape` | 2 | fuel_adapters._parse_france_station, fuel_adapters.normalize_france |
| `tests/unit/test_fuel_adapters.py::test_fuel_kinds_are_normalized` | 2 | fuel_adapters._parse_france_station, fuel_adapters.normalize_france |
| `tests/unit/test_fuel_adapters.py::test_registry_keys_on_country_code` | 1 | fuel_adapters.adapter_for |
| `tests/unit/test_fuel_adapters.py::test_updated_at_is_timezone_aware` | 2 | fuel_adapters._parse_france_station, fuel_adapters.normalize_france |
| `tests/unit/test_geo_and_matching.py::TestDriverMatching::test_no_eligible_driver_returns_none` | 2 | driver_rules.is_eligible, driver_matching_service.find_nearest_driver |
| `tests/unit/test_geo_and_matching.py::TestDriverMatching::test_returns_nearest_eligible_driver` | 8 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, driver_matching_service.find_nearest_driver |
| `tests/unit/test_geo_and_matching.py::TestDriverMatching::test_skips_unavailable_drivers` | 8 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, driver_matching_service.find_nearest_driver |
| `tests/unit/test_geo_and_matching.py::TestDriverMatching::test_vehicle_filter` | 8 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, driver_matching_service.find_nearest_driver |
| `tests/unit/test_geo_and_matching.py::TestHaversine::test_known_distance_tunis_to_la_marsa` | 1 | geo.haversine_km |
| `tests/unit/test_geo_and_matching.py::TestHaversine::test_symmetry` | 1 | geo.haversine_km |
| `tests/unit/test_geo_and_matching.py::TestHaversine::test_zero_distance` | 1 | geo.haversine_km |
| `tests/unit/test_geo_providers.py::TestServiceInjection::test_matching_uses_injected_provider` | 4 | driver_rules.is_eligible, geo.get_shadow_provider, geo.resolve_distance, driver_matching_service.find_nearest_driver |
| `tests/unit/test_geo_providers.py::TestServiceInjection::test_pricing_uses_injected_provider` | 5 | geo.get_shadow_provider, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, pricing_service.quote_delivery |
| `tests/unit/test_geo_providers.py::test_build_provider_registry` | 3 | geo.CircuityAdjustedProvider.__init__, geo.OsrmProvider.__init__, geo.build_provider |
| `tests/unit/test_geo_providers.py::test_circuity_provider_multiplies_inner` | 2 | geo.CircuityAdjustedProvider.__init__, geo.CircuityAdjustedProvider.distance_km |
| `tests/unit/test_geo_providers.py::test_haversine_provider_matches_pure_function` | 2 | geo.HaversineProvider.distance_km, geo.haversine_km |
| `tests/unit/test_geo_providers.py::test_no_shadow_configured_is_silent` | 2 | geo.get_shadow_provider, geo.resolve_distance |
| `tests/unit/test_geo_providers.py::test_osrm_provider_parses_metres_to_km` | 3 | geo.OsrmProvider.__init__, geo.OsrmProvider.distance_km, geo.parse_route_distance |
| `tests/unit/test_geo_providers.py::test_osrm_provider_raises_on_empty_route` | 3 | geo.OsrmProvider.__init__, geo.OsrmProvider.distance_km, geo.parse_route_distance |
| `tests/unit/test_geo_providers.py::test_resolve_distance_survives_shadow_failure` | 1 | geo.resolve_distance |
| `tests/unit/test_geo_providers.py::test_resolve_distance_uses_champion_and_ignores_shadow_value` | 7 | geo.CircuityAdjustedProvider.__init__, geo.CircuityAdjustedProvider.distance_km, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance |
| `tests/unit/test_geocoder.py::test_cache_key_normalizes_case_and_whitespace` | 1 | geocoder._cache_key |
| `tests/unit/test_geocoder.py::test_country_bias_is_omitted_when_unset` | 9 | geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst, geocoder.geocode |
| `tests/unit/test_geocoder.py::test_geocode_miss_stores_and_hit_skips_the_provider` | 9 | geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder._identity_tokens, geocoder._requested_house_number, geocoder._streets_match, geocoder._verify, geocoder._worst, geocoder.geocode |
| `tests/unit/test_geocoder.py::test_unreachable_provider_raises_503_shape` | 4 | geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder.geocode |
| `tests/unit/test_geocoder.py::test_unresolvable_address_raises_422_shape` | 4 | geocoder._cache_key, geocoder._forward, geocoder._http_json, geocoder.geocode |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_assign_rejects_non_pending` | 26 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.assign_driver, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_assign_without_drivers_raises` | 25 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.assign_driver, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_cancel_frees_driver` | 28 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_full_happy_path` | 28 | driver_rules.is_eligible, geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, driver_event_service.record_availability_change, driver_matching_service.find_nearest_driver, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.assign_driver, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_invalid_skip_transition` | 23 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._get_order, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestAssignAndTransitions::test_terminal_states_are_final` | 24 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service._free_driver, order_service._get_order, order_service.create_order, order_service.transition, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestCreateOrder::test_create_pending_order_with_quote` | 21 | geo.HaversineProvider.distance_km, geo.build_provider, geo.get_distance_provider, geo.get_shadow_provider, geo.haversine_km, geo.resolve_distance, pricing_rules.compute_price, pricing_rules.surge_multiplier, demand_service.derive_demand_ratio, eta_model_service.is_serving, eta_service.estimate_eta_minutes, order_service._event, order_service.create_order, pricing_service.quote_delivery, route_service._rounded, route_service.capture_for_order, tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.stamp_payload |
| `tests/unit/test_order_lifecycle.py::TestCreateOrder::test_unknown_customer_raises` | 1 | order_service.create_order |
| `tests/unit/test_pricing_service.py::TestComputePrice::test_base_plus_distance` | 2 | pricing_rules.compute_price, pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestComputePrice::test_min_fee_floor` | 2 | pricing_rules.compute_price, pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestComputePrice::test_negative_demand_rejected` | 1 | pricing_rules.compute_price |
| `tests/unit/test_pricing_service.py::TestComputePrice::test_negative_distance_rejected` | 1 | pricing_rules.compute_price |
| `tests/unit/test_pricing_service.py::TestComputePrice::test_surge_applies_to_subtotal` | 2 | pricing_rules.compute_price, pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestSurgeMultiplier::test_no_surge_below_tier1` | 1 | pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestSurgeMultiplier::test_tier1_at_threshold` | 1 | pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestSurgeMultiplier::test_tier2_at_threshold` | 1 | pricing_rules.surge_multiplier |
| `tests/unit/test_pricing_service.py::TestSurgeMultiplier::test_tier3_caps_extreme_demand` | 1 | pricing_rules.surge_multiplier |
| `tests/unit/test_route_service.py::test_capture_dedupes_by_rounded_pair` | 4 | geo.haversine_km, route_service._endpoint_gaps_m, route_service._rounded, route_service.capture_for_order |
| `tests/unit/test_route_service.py::test_capture_survives_osrm_outage` | 2 | route_service._rounded, route_service.capture_for_order |
| `tests/unit/test_route_service.py::test_geojson_for_order` | 5 | geo.haversine_km, route_service._endpoint_gaps_m, route_service._rounded, route_service.capture_for_order, route_service.geojson_for_order |
| `tests/unit/test_route_service.py::test_geojson_missing_pair_returns_none` | 2 | route_service._rounded, route_service.geojson_for_order |
| `tests/unit/test_tenancy_isolation.py::TestContextResolution::test_a_claim_pins_the_tenant` | 3 | tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.resolve_default |
| `tests/unit/test_tenancy_isolation.py::TestContextResolution::test_without_a_claim_the_default_tenant_answers` | 3 | tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.resolve_default |
| `tests/unit/test_tenancy_isolation.py::TestPricingOverrides::test_effective_settings_merge_tenant_overrides` | 5 | tenant_service.context_tenant_id, tenant_service.default_id, tenant_service.effective_settings, tenant_service.resolve_default, tenant_service.set_overrides |
| `tests/unit/test_tenancy_isolation.py::TestPricingOverrides::test_set_overrides_rejects_unknown_keys` | 2 | tenant_service.resolve_default, tenant_service.set_overrides |
| `tests/unit/test_tenancy_isolation.py::TestPricingOverrides::test_tenant_without_overrides_gets_defaults_untouched` | 2 | tenant_service.context_tenant_id, tenant_service.effective_settings |

</details>

## Change-impact example: `order_service.create_order`

- **Changed function:** `domain.services.order_service.create_order`
- **Reach (the function plus every caller):** `apps.api.routes.orders.create_order`, `domain.services.order_service.create_order`
- **Tests selected the Testoor-with-Python way (word match in the test file):** 25
- **Tests whose recorded tour actually visited the reach:** 34

The two selections disagree in both directions, which is the lesson of this slice:

- **24 tests are missed by text matching** because they call `POST /orders` over HTTP (or create orders through fixtures/helpers) without ever spelling `create_order` in the test file.
- **15 tests are over-selected by text matching** because the word appears somewhere in the file (for example, geocode-precision tests that mention a create-order path in a comment or helper) even though their tour never enters the changed function.

For Python, Testoor's `impact` deliberately reads every word of a test file as a possible name (the book says it cannot see Python comments), so over-selection is safe; the tour record is what turns the selection into evidence. Use both: text selection as the conservative gate, tours as the precise impact list.

## Relation to the real Testoor binary

If the Zig `testoor` binary is built later, the same helpers map to its protocol: `graph_lines` output → `testoor graph --lines`, the `sys.setprofile` watcher's `[testoor node NAME]` lines → `testoor run --graph --ladder`, then `testoor recall` and `testoor impact`. One adaptation is needed first: this repo has two functions named `create_order` (the HTTP route and the service), while Testoor's Python graph format keys functions by plain name. The fallback uses qualified ids (`module.qualname`) to avoid that collision; a future Testoor adapter must disambiguate the names the same way.
