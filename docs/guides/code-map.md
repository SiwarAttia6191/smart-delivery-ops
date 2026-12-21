# Code map — every Python layer as a graph of tests and tours

*Issue #386, generated 2026-12-21 with `scripts/code_map.py` (the stdlib fallback for Testoor's Python flow). Companion to the [order lifecycle slice map](order-lifecycle-map.md).*

The slice map proved the method on one vertical path. This map covers the whole Python codebase in a single pass: one call graph per layer, the whole test suite run as tours (`sys.setprofile`), every function classified as visited or unvisited, and an evidence grade per layer.

## Regenerate

```bash
.venv/Scripts/python.exe scripts/code_map.py
```

The run executes the full suite once (412 tests; 410 touched at least one layer) and writes [assets/code-map.json](assets/code-map.json) plus one Mermaid file per layer under `docs/guides/assets/`.

## Layer summary

| Layer | Nodes | Edges | Visited | Unvisited | Exemplified | Named | Tests touching | Diagram |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **api** | 104 | 36 | 97 | 7 | 97 | 7 | 184 | [api](assets/code-map-api.mmd) |
| **domain** | 154 | 99 | 122 | 32 | 122 | 32 | 299 | [domain](assets/code-map-domain.mmd) |
| **core** | 20 | 5 | 12 | 8 | 12 | 8 | 285 | [core](assets/code-map-core.mmd) |
| **worker** | 30 | 16 | 16 | 14 | 16 | 14 | 32 | [worker](assets/code-map-worker.mmd) |
| **copilot** | 70 | 47 | 59 | 11 | 59 | 11 | 77 | [copilot](assets/code-map-copilot.mmd) |
| **ml** | 53 | 43 | 4 | 49 | 4 | 49 | 4 | [ml](assets/code-map-ml.mmd) |
| **dashboard** | 18 | 7 | 0 | 18 | 0 | 18 | 0 | [dashboard](assets/code-map-dashboard.mmd) |

**Grades (approximate Python mapping):** *exemplified* = at least one passing test visited the function; *observed* = visited only by a non-passing test (none on a green suite); *named* = no test visited it. The book's Python ceiling is `exemplified` (see [testoor.md](testoor.md)).

## How the layers fit together

```mermaid
flowchart LR
  UI["Storefront pages / TestClient"] --> API["apps/api — routes, deps, schemas"]
  API --> DOM["domain — services, rules, models"]
  API --> CORE["core — config, db, security, tenancy"]
  DOM --> CORE
  DOM --> PG[("PostgreSQL / SQLite")]
  DOM -->|"OrderEvent / DriverEvent outbox"| RELAY["apps/worker — relay"]
  RELAY --> KAFKA[("Kafka")]
  KAFKA --> INGEST["apps/worker — ingest"]
  INGEST --> RAW[("raw warehouse tables")]
  RAW --> DBT["dbt — staging + analytics marts"]
  DBT --> DASH["dashboard — Streamlit"]
  DBT --> AIRFLOW["Airflow DAGs"]
  API --> COPILOT["apps/copilot — graph, tools, retrieval"]
  COPILOT --> DOM
  ML["ml — benchmarks, forecast pipeline, evals"] --> REG[("MLflow registry")]
  REG --> DOM
  API --> GEO["OSRM / Nominatim"]
  DOM --> GEO
```

The Python layers are the boxes; the non-Python boundaries are the cylinders and the dbt/Airflow/OSRM services. Each layer below has its own diagram with the real functions and call edges discovered from the AST.

## Layer by layer

### api

FastAPI application (`main.py`), every route module (`apps/api/routes/*.py`), Pydantic schemas, auth dependencies (`deps.py`), tenancy middleware and the rate limiter. Tests drive this layer through `TestClient`; the HTTP handler is the entry node of a tour.

**104 nodes, 36 edges, 97 visited, 7 unvisited; 184 tests enter this layer.** Files: 27.

<details>
<summary>Mermaid diagram — api (104 nodes, 36 edges)</summary>

```mermaid
flowchart LR
  subgraph apps_api_deps["apps.api.deps"]
    n0["current_claims"]
    n1["get_db"]
    n2["require_admin"]
    n3["require_customer"]
    n4["require_driver"]
    n5["require_order_creator"]
    n6["require_transition_caller"]
    n7["require_writer"]
  end
  subgraph apps_api_main["apps.api.main"]
    n8["create_app"]
    n9["lifespan"]
  end
  subgraph apps_api_rate_limit["apps.api.rate_limit"]
    n10["RateLimitMiddleware.dispatch"]
    n11["_bucket_allow"]
    n12["_client_key"]
    n13["_denied"]
    n14["_login_clear"]
    n15["_login_locked"]
    n16["_login_record"]
    n17["_rpm_for"]
    n18["reset_state"]
  end
  subgraph apps_api_routes_addresses["apps.api.routes.addresses"]
    n19["_provider_labels"]
    n20["suggest"]
  end
  subgraph apps_api_routes_analytics["apps.api.routes.analytics"]
    n21["_last_relay_age"]
    n22["_outbox_backlog"]
    n23["_outbox_quarantined"]
    n24["_route_cache_rows"]
    n25["_scoped_sessions"]
    n26["_summary"]
    n27["by_tenant"]
    n28["metrics"]
    n29["summary"]
  end
  subgraph apps_api_routes_auth["apps.api.routes.auth"]
    n30["issue_token"]
  end
  subgraph apps_api_routes_city_config["apps.api.routes.city_config"]
    n31["get_city_config"]
  end
  subgraph apps_api_routes_copilot["apps.api.routes.copilot"]
    n32["_build_providers"]
    n33["_conversation_context"]
    n34["_event_stream_inner"]
    n35["_persist_exchange"]
    n36["_sse"]
    n37["chat"]
    n38["chat_resume"]
    n39["chat_stream"]
  end
  subgraph apps_api_routes_customers["apps.api.routes.customers"]
    n40["_claims_or_none"]
    n41["create_customer"]
    n42["get_customer"]
    n43["issue_customer_otp"]
    n44["list_customers"]
    n45["my_orders"]
    n46["verify_customer_otp"]
  end
  subgraph apps_api_routes_drivers["apps.api.routes.drivers"]
    n47["create_driver"]
    n48["get_driver"]
    n49["list_drivers"]
    n50["my_driver_profile"]
    n51["my_jobs"]
    n52["update_driver"]
  end
  subgraph apps_api_routes_health["apps.api.routes.health"]
    n53["health"]
  end
  subgraph apps_api_routes_imports["apps.api.routes.imports"]
    n54["_parse_rows"]
    n55["download_template"]
    n56["import_entity"]
    n57["preview_entity"]
  end
  subgraph apps_api_routes_knowledge["apps.api.routes.knowledge"]
    n58["_tenant_source"]
    n59["list_documents"]
    n60["upload_document"]
  end
  subgraph apps_api_routes_menu["apps.api.routes.menu"]
    n61["_owned_item"]
    n62["_owned_restaurant"]
    n63["create_menu_item"]
    n64["delete_menu_item"]
    n65["list_menu_items"]
    n66["update_menu_item"]
  end
  subgraph apps_api_routes_onboarding["apps.api.routes.onboarding"]
    n67["issue_staff"]
    n68["readiness"]
  end
  subgraph apps_api_routes_orders["apps.api.routes.orders"]
    n69["assign_driver"]
    n70["create_order"]
    n71["get_order"]
    n72["get_order_route"]
    n73["list_orders"]
    n74["review_order"]
    n75["update_status"]
  end
  subgraph apps_api_routes_payments["apps.api.routes.payments"]
    n76["get_payment"]
    n77["list_payments"]
    n78["pay_order"]
  end
  subgraph apps_api_routes_pricing["apps.api.routes.pricing"]
    n79["get_config"]
    n80["put_config"]
    n81["quote"]
  end
  subgraph apps_api_routes_promotions["apps.api.routes.promotions"]
    n82["create_coupon"]
    n83["deactivate_coupon"]
    n84["list_coupons"]
  end
  subgraph apps_api_routes_restaurants["apps.api.routes.restaurants"]
    n85["create_restaurant"]
    n86["get_restaurant"]
    n87["get_sales_snapshot"]
    n88["get_weekly_report"]
    n89["list_restaurant_reviews"]
    n90["list_restaurants"]
    n91["restaurant_qr"]
    n92["update_pickup_point"]
  end
  subgraph apps_api_routes_routes["apps.api.routes.routes"]
    n93["get_demo_route"]
  end
  subgraph apps_api_routes_tenants["apps.api.routes.tenants"]
    n94["create_tenant"]
    n95["list_tenants"]
  end
  subgraph apps_api_schemas_order["apps.api.schemas.order"]
    n96["OrderCreate.check_dropoff"]
    n97["OrderStatusUpdate.reject_assigned_via_status"]
  end
  subgraph apps_api_schemas_pricing["apps.api.schemas.pricing"]
    n98["QuoteRequest.check_dropoff"]
    n99["QuoteRequest.check_pickup"]
  end
  subgraph apps_api_schemas_promotions["apps.api.schemas.promotions"]
    n100["CouponCreate.normalize"]
  end
  subgraph apps_api_schemas_restaurant["apps.api.schemas.restaurant"]
    n101["PickupPointUpdate.check_pickup"]
  end
  subgraph apps_api_tenancy_middleware["apps.api.tenancy_middleware"]
    n102["TenantScopeMiddleware.__call__"]
    n103["TenantScopeMiddleware.__init__"]
  end
  n10 --> n11
  n10 --> n12
  n10 --> n13
  n10 --> n14
  n10 --> n15
  n10 --> n16
  n10 --> n17
  n20 --> n19
  n21 --> n25
  n22 --> n25
  n27 --> n26
  n28 --> n21
  n28 --> n22
  n28 --> n23
  n28 --> n24
  n28 --> n26
  n29 --> n26
  n34 --> n35
  n34 --> n36
  n37 --> n32
  n37 --> n33
  n37 --> n35
  n38 --> n32
  n38 --> n33
  n38 --> n35
  n39 --> n32
  n39 --> n33
  n39 --> n34
  n56 --> n54
  n57 --> n54
  n60 --> n58
  n63 --> n62
  n64 --> n61
  n65 --> n62
  n66 --> n61
  n80 --> n79
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 visited;
  class n1 unvisited;
  class n2 visited;
  class n3 visited;
  class n4 visited;
  class n5 visited;
  class n6 visited;
  class n7 visited;
  class n8 unvisited;
  class n9 unvisited;
  class n10 visited;
  class n11 visited;
  class n12 visited;
  class n13 visited;
  class n14 visited;
  class n15 visited;
  class n16 visited;
  class n17 visited;
  class n18 visited;
  class n19 visited;
  class n20 visited;
  class n21 visited;
  class n22 visited;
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
  class n34 visited;
  class n35 visited;
  class n36 visited;
  class n37 visited;
  class n38 visited;
  class n39 visited;
  class n40 visited;
  class n41 visited;
  class n42 visited;
  class n43 visited;
  class n44 visited;
  class n45 visited;
  class n46 visited;
  class n47 visited;
  class n48 unvisited;
  class n49 visited;
  class n50 unvisited;
  class n51 visited;
  class n52 visited;
  class n53 visited;
  class n54 visited;
  class n55 visited;
  class n56 visited;
  class n57 visited;
  class n58 visited;
  class n59 visited;
  class n60 visited;
  class n61 visited;
  class n62 visited;
  class n63 visited;
  class n64 visited;
  class n65 visited;
  class n66 visited;
  class n67 visited;
  class n68 visited;
  class n69 visited;
  class n70 visited;
  class n71 visited;
  class n72 visited;
  class n73 visited;
  class n74 visited;
  class n75 visited;
  class n76 visited;
  class n77 visited;
  class n78 visited;
  class n79 visited;
  class n80 visited;
  class n81 visited;
  class n82 visited;
  class n83 visited;
  class n84 visited;
  class n85 visited;
  class n86 visited;
  class n87 visited;
  class n88 visited;
  class n89 visited;
  class n90 visited;
  class n91 visited;
  class n92 visited;
  class n93 visited;
  class n94 visited;
  class n95 unvisited;
  class n96 visited;
  class n97 visited;
  class n98 visited;
  class n99 visited;
  class n100 visited;
  class n101 visited;
  class n102 visited;
  class n103 unvisited;
```

</details>

**Unvisited functions and why**

- `apps.api.deps.get_db` — overridden by the test fixture, so the real dependency is never called in tests.
- `apps.api.main.create_app`, `lifespan` — executed at import/startup, outside the per-test profile window.
- `apps.api.tenancy_middleware.TenantScopeMiddleware.__init__` — constructed at startup, outside the test-call window.
- `apps.api.routes.drivers.get_driver`, `my_driver_profile`, `apps.api.routes.tenants.list_tenants` — routes with no test in the current suite.

<details>
<summary>Full unvisited list (7)</summary>

- `apps.api.deps.get_db`
- `apps.api.main.create_app`
- `apps.api.main.lifespan`
- `apps.api.routes.drivers.get_driver`
- `apps.api.routes.drivers.my_driver_profile`
- `apps.api.routes.tenants.list_tenants`
- `apps.api.tenancy_middleware.TenantScopeMiddleware.__init__`

</details>

### domain

SQLAlchemy models, pure rules (`geo`, `pricing_rules`, `driver_rules`) and the use-case services (`order_service`, `pricing_service`, `promotion_service`, `demand_service`, `eta_service`, `eta_model_service`, `geocoder`, `route_service`, `driver_matching_service`, `driver_event_service`, `tenant_service`, `fuel_service`, `import_service`, `payment_service`, `review_service`, `sales_service`, `memory_service`, `customer_identity_service`, `deployment_service`).

**154 nodes, 99 edges, 122 visited, 32 unvisited; 299 tests enter this layer.** Files: 48.

<details>
<summary>Mermaid diagram — domain (154 nodes, 99 edges)</summary>

```mermaid
flowchart LR
  subgraph domain_city_config["domain.city_config"]
    n0["CityConfig._valid_iana_zone"]
    n1["available_cities"]
    n2["ensure_business_timezone"]
    n3["load_city_config"]
    n4["load_city_manifest_json"]
  end
  subgraph domain_models_conversation["domain.models.conversation"]
    n5["Conversation.__repr__"]
    n6["ConversationMessage.__repr__"]
    n7["_utcnow"]
  end
  subgraph domain_models_coupon["domain.models.coupon"]
    n8["Coupon.__repr__"]
    n9["_utcnow"]
  end
  subgraph domain_models_customer["domain.models.customer"]
    n10["Customer.__repr__"]
    n11["_utcnow"]
  end
  subgraph domain_models_customer_otp["domain.models.customer_otp"]
    n12["CustomerOtp.__repr__"]
    n13["_utcnow"]
  end
  subgraph domain_models_demand_forecast["domain.models.demand_forecast"]
    n14["DemandForecast.__repr__"]
    n15["_utcnow"]
  end
  subgraph domain_models_deployment_state["domain.models.deployment_state"]
    n16["DeploymentState.__repr__"]
    n17["_utcnow"]
  end
  subgraph domain_models_driver["domain.models.driver"]
    n18["Driver.__repr__"]
    n19["_utcnow"]
  end
  subgraph domain_models_driver_event["domain.models.driver_event"]
    n20["_utcnow"]
  end
  subgraph domain_models_driver_relay_dead_letter["domain.models.driver_relay_dead_letter"]
    n21["_utcnow"]
  end
  subgraph domain_models_fuel_station["domain.models.fuel_station"]
    n22["FuelPriceStation.__repr__"]
    n23["_utcnow"]
  end
  subgraph domain_models_geocode_cache["domain.models.geocode_cache"]
    n24["GeocodeCache.__repr__"]
    n25["_utcnow"]
  end
  subgraph domain_models_knowledge_chunk["domain.models.knowledge_chunk"]
    n26["KnowledgeChunk.__repr__"]
    n27["_utcnow"]
  end
  subgraph domain_models_memory["domain.models.memory"]
    n28["Memory.__repr__"]
    n29["_utcnow"]
  end
  subgraph domain_models_menu_item["domain.models.menu_item"]
    n30["MenuItem.__repr__"]
    n31["_utcnow"]
  end
  subgraph domain_models_order["domain.models.order"]
    n32["Order.delivery_minutes"]
    n33["_utcnow"]
    n34["_uuid"]
  end
  subgraph domain_models_order_event["domain.models.order_event"]
    n35["_utcnow"]
  end
  subgraph domain_models_payment["domain.models.payment"]
    n36["Payment.__repr__"]
    n37["_utcnow"]
  end
  subgraph domain_models_relay_dead_letter["domain.models.relay_dead_letter"]
    n38["_utcnow"]
  end
  subgraph domain_models_relay_state["domain.models.relay_state"]
    n39["_utcnow"]
  end
  subgraph domain_models_restaurant["domain.models.restaurant"]
    n40["Restaurant.__repr__"]
    n41["_utcnow"]
  end
  subgraph domain_models_review["domain.models.review"]
    n42["OrderReview.__repr__"]
    n43["_utcnow"]
  end
  subgraph domain_models_route_cache["domain.models.route_cache"]
    n44["RouteCache.__repr__"]
    n45["_utcnow"]
  end
  subgraph domain_models_tenant["domain.models.tenant"]
    n46["Tenant.__repr__"]
    n47["_utcnow"]
  end
  subgraph domain_models_user["domain.models.user"]
    n48["User.__repr__"]
    n49["_utcnow"]
  end
  subgraph domain_rules_driver_rules["domain.rules.driver_rules"]
    n50["assert_valid_vehicle"]
    n51["is_eligible"]
  end
  subgraph domain_rules_geo["domain.rules.geo"]
    n52["CircuityAdjustedProvider.__init__"]
    n53["CircuityAdjustedProvider.distance_km"]
    n54["DistanceProvider.distance_km"]
    n55["HaversineProvider.distance_km"]
    n56["OsrmProvider.__init__"]
    n57["OsrmProvider.distance_km"]
    n58["build_provider"]
    n59["get_distance_provider"]
    n60["get_shadow_provider"]
    n61["haversine_km"]
    n62["parse_route_distance"]
    n63["resolve_distance"]
  end
  subgraph domain_rules_pricing_rules["domain.rules.pricing_rules"]
    n64["PriceBreakdown.as_dict"]
    n65["compute_price"]
    n66["surge_multiplier"]
  end
  subgraph domain_services_customer_identity_service["domain.services.customer_identity_service"]
    n67["_code"]
    n68["_hash"]
    n69["issue_otp"]
    n70["otp_ttl_seconds"]
    n71["verify_otp"]
  end
  subgraph domain_services_demand_service["domain.services.demand_service"]
    n72["derive_demand_ratio"]
  end
  subgraph domain_services_deployment_service["domain.services.deployment_service"]
    n73["incarnation_for"]
    n74["reset_cache"]
  end
  subgraph domain_services_driver_event_service["domain.services.driver_event_service"]
    n75["_last_evented_position"]
    n76["_last_location_update_position"]
    n77["record_availability_change"]
    n78["record_location_update"]
    n79["sweep_stale_drivers"]
  end
  subgraph domain_services_driver_matching_service["domain.services.driver_matching_service"]
    n80["find_nearest_driver"]
  end
  subgraph domain_services_eta_model_service["domain.services.eta_model_service"]
    n81["_registry_version"]
    n82["build_features"]
    n83["estimate_eta_minutes"]
    n84["is_serving"]
    n85["load_from_registry"]
    n86["refresh_if_stale"]
    n87["reset_state"]
  end
  subgraph domain_services_eta_service["domain.services.eta_service"]
    n88["estimate_eta_minutes"]
  end
  subgraph domain_services_fuel_adapters["domain.services.fuel_adapters"]
    n89["_parse_france_station"]
    n90["adapter_for"]
    n91["normalize_france"]
  end
  subgraph domain_services_fuel_service["domain.services.fuel_service"]
    n92["_compute"]
    n93["actual"]
    n94["estimate"]
    n95["nearest_station_price"]
  end
  subgraph domain_services_geocoder["domain.services.geocoder"]
    n96["_cache_key"]
    n97["_forward"]
    n98["_http_json"]
    n99["_identity_tokens"]
    n100["_requested_house_number"]
    n101["_reverse"]
    n102["_snap"]
    n103["_streets_match"]
    n104["_verify"]
    n105["_worst"]
    n106["geocode"]
  end
  subgraph domain_services_import_service["domain.services.import_service"]
    n107["_classify"]
    n108["_find_existing"]
    n109["_pace"]
    n110["_row_values"]
    n111["_validate_and_geocode"]
    n112["import_rows"]
    n113["preview_rows"]
  end
  subgraph domain_services_memory_service["domain.services.memory_service"]
    n114["recent_facts"]
    n115["remember"]
  end
  subgraph domain_services_order_service["domain.services.order_service"]
    n116["_event"]
    n117["_free_driver"]
    n118["_get_order"]
    n119["assign_driver"]
    n120["create_order"]
    n121["driver_distance_snapshot"]
    n122["get_order"]
    n123["list_orders"]
    n124["transition"]
  end
  subgraph domain_services_payment_service["domain.services.payment_service"]
    n125["PaymentProvider.charge"]
    n126["SandboxProvider.charge"]
    n127["StripeProvider.__init__"]
    n128["StripeProvider.charge"]
    n129["get_payment"]
    n130["list_payments"]
    n131["pay_order"]
    n132["resolve_provider"]
  end
  subgraph domain_services_pricing_service["domain.services.pricing_service"]
    n133["Quote.as_dict"]
    n134["quote_delivery"]
  end
  subgraph domain_services_promotion_service["domain.services.promotion_service"]
    n135["_expired"]
    n136["active_coupon"]
    n137["apply_discount"]
  end
  subgraph domain_services_review_service["domain.services.review_service"]
    n138["create_review"]
    n139["list_for_restaurant"]
  end
  subgraph domain_services_route_service["domain.services.route_service"]
    n140["_endpoint_gaps_m"]
    n141["_fetch_geometry"]
    n142["_rounded"]
    n143["capture_for_order"]
    n144["geojson_for_order"]
  end
  subgraph domain_services_sales_service["domain.services.sales_service"]
    n145["snapshot"]
    n146["weekly_report"]
  end
  subgraph domain_services_tenant_service["domain.services.tenant_service"]
    n147["by_slug"]
    n148["context_tenant_id"]
    n149["default_id"]
    n150["effective_settings"]
    n151["resolve_default"]
    n152["set_overrides"]
    n153["stamp_payload"]
  end
  n3 --> n1
  n55 --> n61
  n57 --> n62
  n59 --> n58
  n60 --> n58
  n63 --> n59
  n63 --> n60
  n65 --> n66
  n69 --> n67
  n69 --> n68
  n71 --> n68
  n77 --> n153
  n78 --> n61
  n78 --> n75
  n78 --> n76
  n78 --> n153
  n79 --> n77
  n80 --> n51
  n80 --> n63
  n83 --> n82
  n83 --> n86
  n86 --> n81
  n86 --> n85
  n91 --> n89
  n93 --> n92
  n94 --> n92
  n95 --> n61
  n97 --> n98
  n101 --> n98
  n103 --> n99
  n104 --> n100
  n104 --> n101
  n104 --> n102
  n104 --> n103
  n104 --> n105
  n106 --> n96
  n106 --> n97
  n106 --> n104
  n108 --> n148
  n111 --> n106
  n111 --> n109
  n112 --> n107
  n112 --> n108
  n112 --> n110
  n112 --> n111
  n112 --> n148
  n113 --> n107
  n113 --> n108
  n113 --> n110
  n113 --> n111
  n114 --> n148
  n115 --> n148
  n116 --> n153
  n117 --> n77
  n119 --> n77
  n119 --> n80
  n119 --> n116
  n119 --> n118
  n120 --> n72
  n120 --> n83
  n120 --> n84
  n120 --> n88
  n120 --> n106
  n120 --> n116
  n120 --> n134
  n120 --> n136
  n120 --> n137
  n120 --> n143
  n120 --> n148
  n120 --> n150
  n121 --> n61
  n122 --> n118
  n124 --> n116
  n124 --> n117
  n124 --> n118
  n129 --> n148
  n130 --> n148
  n131 --> n132
  n131 --> n148
  n131 --> n153
  n134 --> n63
  n134 --> n65
  n136 --> n135
  n136 --> n148
  n138 --> n148
  n139 --> n148
  n140 --> n61
  n143 --> n61
  n143 --> n140
  n143 --> n141
  n143 --> n142
  n144 --> n142
  n145 --> n3
  n145 --> n93
  n146 --> n3
  n146 --> n93
  n148 --> n149
  n149 --> n151
  n150 --> n148
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 visited;
  class n1 visited;
  class n2 visited;
  class n3 visited;
  class n4 visited;
  class n5 unvisited;
  class n6 unvisited;
  class n7 visited;
  class n8 unvisited;
  class n9 visited;
  class n10 unvisited;
  class n11 visited;
  class n12 unvisited;
  class n13 visited;
  class n14 unvisited;
  class n15 visited;
  class n16 unvisited;
  class n17 visited;
  class n18 unvisited;
  class n19 visited;
  class n20 visited;
  class n21 visited;
  class n22 unvisited;
  class n23 unvisited;
  class n24 unvisited;
  class n25 visited;
  class n26 unvisited;
  class n27 visited;
  class n28 unvisited;
  class n29 visited;
  class n30 unvisited;
  class n31 visited;
  class n32 visited;
  class n33 visited;
  class n34 visited;
  class n35 visited;
  class n36 unvisited;
  class n37 visited;
  class n38 unvisited;
  class n39 visited;
  class n40 unvisited;
  class n41 visited;
  class n42 unvisited;
  class n43 visited;
  class n44 unvisited;
  class n45 visited;
  class n46 unvisited;
  class n47 visited;
  class n48 unvisited;
  class n49 visited;
  class n50 unvisited;
  class n51 visited;
  class n52 visited;
  class n53 visited;
  class n54 unvisited;
  class n55 visited;
  class n56 visited;
  class n57 visited;
  class n58 visited;
  class n59 visited;
  class n60 visited;
  class n61 visited;
  class n62 visited;
  class n63 visited;
  class n64 unvisited;
  class n65 visited;
  class n66 visited;
  class n67 visited;
  class n68 visited;
  class n69 visited;
  class n70 visited;
  class n71 visited;
  class n72 visited;
  class n73 visited;
  class n74 visited;
  class n75 visited;
  class n76 visited;
  class n77 visited;
  class n78 visited;
  class n79 visited;
  class n80 visited;
  class n81 visited;
  class n82 visited;
  class n83 visited;
  class n84 visited;
  class n85 unvisited;
  class n86 visited;
  class n87 visited;
  class n88 visited;
  class n89 visited;
  class n90 visited;
  class n91 visited;
  class n92 visited;
  class n93 visited;
  class n94 visited;
  class n95 visited;
  class n96 visited;
  class n97 visited;
  class n98 visited;
  class n99 visited;
  class n100 visited;
  class n101 unvisited;
  class n102 unvisited;
  class n103 visited;
  class n104 visited;
  class n105 visited;
  class n106 visited;
  class n107 visited;
  class n108 visited;
  class n109 visited;
  class n110 visited;
  class n111 visited;
  class n112 visited;
  class n113 visited;
  class n114 visited;
  class n115 unvisited;
  class n116 visited;
  class n117 visited;
  class n118 visited;
  class n119 visited;
  class n120 visited;
  class n121 unvisited;
  class n122 visited;
  class n123 visited;
  class n124 visited;
  class n125 unvisited;
  class n126 visited;
  class n127 visited;
  class n128 visited;
  class n129 visited;
  class n130 visited;
  class n131 visited;
  class n132 visited;
  class n133 unvisited;
  class n134 visited;
  class n135 visited;
  class n136 visited;
  class n137 visited;
  class n138 visited;
  class n139 visited;
  class n140 visited;
  class n141 unvisited;
  class n142 visited;
  class n143 visited;
  class n144 visited;
  class n145 visited;
  class n146 visited;
  class n147 visited;
  class n148 visited;
  class n149 visited;
  class n150 visited;
  class n151 visited;
  class n152 visited;
  class n153 visited;
```

</details>

**Unvisited functions and why**

- **18 `__repr__` methods** on the SQLAlchemy models — debug helpers, never called by tests.
- `domain.services.geocoder._reverse` / `_snap`, `domain.services.route_service._fetch_geometry` — deliberately stubbed by autouse fixtures in `tests/conftest.py`.
- `domain.services.eta_model_service.load_from_registry` — real MLflow load; skipped unless `ETA_MODEL_SOURCE=registry` and monkeypatched in hardening tests.
- `domain.rules.driver_rules.assert_valid_vehicle`, `domain.services.order_service.driver_distance_snapshot` — no caller in the repo.
- `domain.rules.geo.DistanceProvider.distance_km`, `domain.services.payment_service.PaymentProvider.charge` — abstract base methods overridden by concrete providers.
- `domain.rules.pricing_rules.PriceBreakdown.as_dict`, `domain.services.pricing_service.Quote.as_dict` — no caller on the tested paths.
- `domain.services.memory_service.remember`, `domain.models.fuel_station._utcnow`, `domain.models.relay_dead_letter._utcnow` — not exercised by the current test set.

<details>
<summary>Full unvisited list (32)</summary>

- `domain.models.conversation.Conversation.__repr__`
- `domain.models.conversation.ConversationMessage.__repr__`
- `domain.models.coupon.Coupon.__repr__`
- `domain.models.customer.Customer.__repr__`
- `domain.models.customer_otp.CustomerOtp.__repr__`
- `domain.models.demand_forecast.DemandForecast.__repr__`
- `domain.models.deployment_state.DeploymentState.__repr__`
- `domain.models.driver.Driver.__repr__`
- `domain.models.fuel_station.FuelPriceStation.__repr__`
- `domain.models.fuel_station._utcnow`
- `domain.models.geocode_cache.GeocodeCache.__repr__`
- `domain.models.knowledge_chunk.KnowledgeChunk.__repr__`
- `domain.models.memory.Memory.__repr__`
- `domain.models.menu_item.MenuItem.__repr__`
- `domain.models.payment.Payment.__repr__`
- `domain.models.relay_dead_letter._utcnow`
- `domain.models.restaurant.Restaurant.__repr__`
- `domain.models.review.OrderReview.__repr__`
- `domain.models.route_cache.RouteCache.__repr__`
- `domain.models.tenant.Tenant.__repr__`
- `domain.models.user.User.__repr__`
- `domain.rules.driver_rules.assert_valid_vehicle`
- `domain.rules.geo.DistanceProvider.distance_km`
- `domain.rules.pricing_rules.PriceBreakdown.as_dict`
- `domain.services.eta_model_service.load_from_registry`
- `domain.services.geocoder._reverse`
- `domain.services.geocoder._snap`
- `domain.services.memory_service.remember`
- `domain.services.order_service.driver_distance_snapshot`
- `domain.services.payment_service.PaymentProvider.charge`
- `domain.services.pricing_service.Quote.as_dict`
- `domain.services.route_service._fetch_geometry`

</details>

### core

Cross-cutting infrastructure: settings (`core.config`), database engine and migrations, typed exceptions, logging, security/tokens, tenancy helpers and constants.

**20 nodes, 5 edges, 12 visited, 8 unvisited; 285 tests enter this layer.** Files: 6.

<details>
<summary>Mermaid diagram — core (20 nodes, 5 edges)</summary>

```mermaid
flowchart LR
  subgraph core_config["core.config"]
    n0["Settings._absorb_secret_files"]
    n1["_url_with_password"]
    n2["get_settings"]
  end
  subgraph core_database["core.database"]
    n3["create_all"]
    n4["run_migrations"]
  end
  subgraph core_exceptions["core.exceptions"]
    n5["ImportRejectedError.__init__"]
  end
  subgraph core_logging["core.logging"]
    n6["configure_logging"]
  end
  subgraph core_security["core.security"]
    n7["create_access_token"]
    n8["decode_access_token"]
    n9["hash_password"]
    n10["role_can_write"]
    n11["verify_password"]
  end
  subgraph core_tenancy["core.tenancy"]
    n12["_guc_value"]
    n13["_pin_transaction_tenant"]
    n14["_seed_default_tenant"]
    n15["_set_bypass"]
    n16["install_listeners"]
    n17["mark_tenant_bypass"]
    n18["reset_request_tenant"]
    n19["set_request_tenant"]
  end
  n0 --> n1
  n7 --> n2
  n8 --> n2
  n13 --> n12
  n17 --> n15
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 visited;
  class n1 visited;
  class n2 unvisited;
  class n3 unvisited;
  class n4 unvisited;
  class n5 visited;
  class n6 unvisited;
  class n7 visited;
  class n8 visited;
  class n9 visited;
  class n10 visited;
  class n11 visited;
  class n12 unvisited;
  class n13 visited;
  class n14 visited;
  class n15 unvisited;
  class n16 unvisited;
  class n17 unvisited;
  class n18 visited;
  class n19 visited;
```

</details>

**Unvisited functions and why**

- `core.config.get_settings` — memoized on first import/collection, before the per-test profile window.
- `core.database.create_all`, `core.database.run_migrations` — tests create the schema directly; the Alembic path is covered by the migration-parity and data-plane-smoke lanes.
- `core.logging.configure_logging` — application startup.
- `core.tenancy._guc_value`, `_set_bypass`, `install_listeners`, `mark_tenant_bypass` — Postgres Row-Level Security helpers; the SQLite unit suite does not exercise them (the live Postgres smoke does).

<details>
<summary>Full unvisited list (8)</summary>

- `core.config.get_settings`
- `core.database.create_all`
- `core.database.run_migrations`
- `core.logging.configure_logging`
- `core.tenancy._guc_value`
- `core.tenancy._set_bypass`
- `core.tenancy.install_listeners`
- `core.tenancy.mark_tenant_bypass`

</details>

### worker

The data plane: the outbox relay (`relay.py`) that publishes order/driver events to Kafka, and the warehouse ingest (`ingest.py`) that writes raw events with per-event dedupe.

**30 nodes, 16 edges, 16 visited, 14 unvisited; 32 tests enter this layer.** Files: 2.

<details>
<summary>Mermaid diagram — worker (30 nodes, 16 edges)</summary>

```mermaid
flowchart LR
  subgraph apps_worker_ingest["apps.worker.ingest"]
    n0["RawDriverEventStore.__init__"]
    n1["RawEventStore.__init__"]
    n2["RawEventStore._dead_letter_table"]
    n3["RawEventStore._ensure_database"]
    n4["RawEventStore._qualified"]
    n5["RawEventStore._quarantine"]
    n6["RawEventStore.ensure"]
    n7["RawEventStore.store"]
    n8["_parse_message"]
    n9["_request_shutdown"]
    n10["main"]
    n11["parse_driver_message"]
    n12["parse_message"]
  end
  subgraph apps_worker_relay["apps.worker.relay"]
    n13["EventPublisher.flush"]
    n14["EventPublisher.produce"]
    n15["EventPublisher.take_delivery_failures"]
    n16["KafkaEventPublisher.__init__"]
    n17["KafkaEventPublisher._on_delivery"]
    n18["KafkaEventPublisher.flush"]
    n19["KafkaEventPublisher.produce"]
    n20["KafkaEventPublisher.take_delivery_failures"]
    n21["_relay_once"]
    n22["_request_shutdown"]
    n23["driver_event_record"]
    n24["event_record"]
    n25["main"]
    n26["migrate_legacy_deployment"]
    n27["relay_driver_events_once"]
    n28["relay_once"]
    n29["set_incarnation"]
  end
  n5 --> n2
  n6 --> n2
  n6 --> n3
  n6 --> n4
  n7 --> n4
  n7 --> n5
  n10 --> n11
  n10 --> n12
  n11 --> n8
  n12 --> n8
  n25 --> n26
  n25 --> n27
  n25 --> n28
  n25 --> n29
  n27 --> n21
  n28 --> n21
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 visited;
  class n1 visited;
  class n2 visited;
  class n3 unvisited;
  class n4 visited;
  class n5 visited;
  class n6 visited;
  class n7 visited;
  class n8 visited;
  class n9 unvisited;
  class n10 unvisited;
  class n11 visited;
  class n12 visited;
  class n13 unvisited;
  class n14 unvisited;
  class n15 unvisited;
  class n16 unvisited;
  class n17 unvisited;
  class n18 unvisited;
  class n19 unvisited;
  class n20 unvisited;
  class n21 visited;
  class n22 unvisited;
  class n23 visited;
  class n24 visited;
  class n25 unvisited;
  class n26 unvisited;
  class n27 visited;
  class n28 visited;
  class n29 visited;
```

</details>

**Unvisited functions and why**

- `apps.worker.relay.main`, `apps.worker.ingest.main`, `_request_shutdown` — container entrypoints and signal handling, not imported by unit tests.
- `apps.worker.relay.KafkaEventPublisher.*`, `EventPublisher.produce/flush/take_delivery_failures` — the real Kafka publisher; unit tests use a fake publisher and assert the relay state machine.
- `apps.worker.relay.migrate_legacy_deployment`, `apps.worker.ingest.RawEventStore._ensure_database` — startup schema plumbing.

<details>
<summary>Full unvisited list (14)</summary>

- `apps.worker.ingest.RawEventStore._ensure_database`
- `apps.worker.ingest._request_shutdown`
- `apps.worker.ingest.main`
- `apps.worker.relay.EventPublisher.flush`
- `apps.worker.relay.EventPublisher.produce`
- `apps.worker.relay.EventPublisher.take_delivery_failures`
- `apps.worker.relay.KafkaEventPublisher.__init__`
- `apps.worker.relay.KafkaEventPublisher._on_delivery`
- `apps.worker.relay.KafkaEventPublisher.flush`
- `apps.worker.relay.KafkaEventPublisher.produce`
- `apps.worker.relay.KafkaEventPublisher.take_delivery_failures`
- `apps.worker.relay._request_shutdown`
- `apps.worker.relay.main`
- `apps.worker.relay.migrate_legacy_deployment`

</details>

### copilot

The LangGraph supervisor (`graph.py`), governed tools (`tools.py`), retrieval and corpus (`retriever.py`, `corpus.py`), guardrails, provider adapters, the incident narrator, evals and tracing.

**70 nodes, 47 edges, 59 visited, 11 unvisited; 77 tests enter this layer.** Files: 15.

<details>
<summary>Mermaid diagram — copilot (70 nodes, 47 edges)</summary>

```mermaid
flowchart LR
  subgraph apps_copilot_corpus["apps.copilot.corpus"]
    n0["add_chunk"]
  end
  subgraph apps_copilot_eval_sink["apps.copilot.eval_sink"]
    n1["_langsmith_client"]
    n2["_verdict_comment"]
    n3["dispatch"]
    n4["log_to_langsmith"]
    n5["sinks"]
  end
  subgraph apps_copilot_evals["apps.copilot.evals"]
    n6["_extract_tool_sequence"]
    n7["_scripted_provider_for"]
    n8["_shape_checks"]
    n9["load_eval_set"]
    n10["run_case"]
    n11["run_eval"]
  end
  subgraph apps_copilot_graph["apps.copilot.graph"]
    n12["_checkpoint_dsn"]
    n13["_current_session"]
    n14["_postgres_checkpointer"]
    n15["_reduce_messages"]
    n16["_summarize_failures"]
    n17["bind_session"]
    n18["build_graph"]
    n19["run_copilot"]
  end
  subgraph apps_copilot_guardrails["apps.copilot.guardrails"]
    n20["screen_question"]
  end
  subgraph apps_copilot_narrator["apps.copilot.narrator"]
    n21["_get_json"]
    n22["_get_prometheus"]
    n23["_live_provider"]
    n24["_prompt_text"]
    n25["_scripted_narration"]
    n26["attach_narration"]
    n27["gather_evidence"]
    n28["narrate"]
  end
  subgraph apps_copilot_providers_base["apps.copilot.providers.base"]
    n29["Provider.chat"]
    n30["ProviderReply.model_dump"]
    n31["ProviderReply.wants_tools"]
    n32["ToolCall.model_dump"]
  end
  subgraph apps_copilot_providers_embeddings["apps.copilot.providers.embeddings"]
    n33["HashEmbeddings.embed"]
    n34["OpenAIEmbeddings.__init__"]
    n35["OpenAIEmbeddings._lazy_client"]
    n36["OpenAIEmbeddings.embed"]
    n37["_hash_vector"]
    n38["_provider"]
    n39["embed"]
    n40["embed_strict"]
  end
  subgraph apps_copilot_providers_factory["apps.copilot.providers.factory"]
    n41["build_provider_chain"]
    n42["build_scripted_provider"]
  end
  subgraph apps_copilot_providers_openai_client["apps.copilot.providers.openai_client"]
    n43["OpenAIProvider.__init__"]
    n44["OpenAIProvider._to_sdk_messages"]
    n45["OpenAIProvider._to_sdk_tools"]
    n46["OpenAIProvider.chat"]
  end
  subgraph apps_copilot_providers_scripted["apps.copilot.providers.scripted"]
    n47["ScriptedProvider.__init__"]
    n48["ScriptedProvider.chat"]
  end
  subgraph apps_copilot_retriever["apps.copilot.retriever"]
    n49["_cosine"]
    n50["_parse_vector"]
    n51["chunk_document"]
    n52["search_docs"]
    n53["search_docs_tool"]
  end
  subgraph apps_copilot_studio_graph["apps.copilot.studio_graph"]
    n54["_studio_provider"]
    n55["make_graph"]
  end
  subgraph apps_copilot_tools["apps.copilot.tools"]
    n56["ToolSpec.validate"]
    n57["_analytics_by_tenant"]
    n58["_analytics_summary"]
    n59["_caller_can_write"]
    n60["_forecast_next_24h"]
    n61["_mark_item_sold_out"]
    n62["_orders_recent"]
    n63["_recall_facts"]
    n64["_remember_fact"]
    n65["_search_docs"]
    n66["build_registry"]
    n67["execute_tool"]
    n68["tool_schemas"]
  end
  subgraph apps_copilot_tracing["apps.copilot.tracing"]
    n69["trace_run"]
  end
  n3 --> n4
  n3 --> n5
  n4 --> n1
  n4 --> n2
  n9 --> n66
  n10 --> n6
  n10 --> n7
  n10 --> n8
  n10 --> n19
  n10 --> n20
  n10 --> n66
  n11 --> n9
  n11 --> n10
  n14 --> n12
  n18 --> n13
  n18 --> n67
  n18 --> n68
  n19 --> n14
  n19 --> n16
  n19 --> n17
  n19 --> n18
  n19 --> n69
  n26 --> n27
  n26 --> n28
  n27 --> n21
  n27 --> n22
  n28 --> n23
  n28 --> n24
  n28 --> n25
  n33 --> n37
  n36 --> n35
  n39 --> n37
  n40 --> n38
  n41 --> n42
  n46 --> n44
  n46 --> n45
  n52 --> n39
  n52 --> n49
  n52 --> n50
  n53 --> n52
  n54 --> n41
  n55 --> n17
  n55 --> n18
  n55 --> n54
  n55 --> n66
  n61 --> n59
  n64 --> n59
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
  class n9 visited;
  class n10 visited;
  class n11 visited;
  class n12 visited;
  class n13 visited;
  class n14 visited;
  class n15 visited;
  class n16 visited;
  class n17 visited;
  class n18 visited;
  class n19 visited;
  class n20 visited;
  class n21 visited;
  class n22 visited;
  class n23 visited;
  class n24 visited;
  class n25 visited;
  class n26 visited;
  class n27 visited;
  class n28 visited;
  class n29 unvisited;
  class n30 visited;
  class n31 visited;
  class n32 visited;
  class n33 unvisited;
  class n34 unvisited;
  class n35 unvisited;
  class n36 unvisited;
  class n37 visited;
  class n38 unvisited;
  class n39 visited;
  class n40 unvisited;
  class n41 visited;
  class n42 visited;
  class n43 visited;
  class n44 visited;
  class n45 visited;
  class n46 visited;
  class n47 visited;
  class n48 visited;
  class n49 visited;
  class n50 visited;
  class n51 visited;
  class n52 visited;
  class n53 unvisited;
  class n54 unvisited;
  class n55 unvisited;
  class n56 visited;
  class n57 visited;
  class n58 visited;
  class n59 visited;
  class n60 visited;
  class n61 visited;
  class n62 visited;
  class n63 unvisited;
  class n64 visited;
  class n65 visited;
  class n66 visited;
  class n67 visited;
  class n68 visited;
  class n69 visited;
```

</details>

**Unvisited functions and why**

- `apps.copilot.providers.base.Provider.chat` — abstract base method.
- `apps.copilot.providers.embeddings.*` — the hash/OpenAI embedding provider; tests use the scripted provider or monkeypatch embeddings.
- `apps.copilot.studio_graph.*` — LangGraph Studio visualisation entry point.
- `apps.copilot.retriever.search_docs_tool`, `apps.copilot.tools._recall_facts` — tool wrappers not reached by the current unit/integration set.

<details>
<summary>Full unvisited list (11)</summary>

- `apps.copilot.providers.base.Provider.chat`
- `apps.copilot.providers.embeddings.HashEmbeddings.embed`
- `apps.copilot.providers.embeddings.OpenAIEmbeddings.__init__`
- `apps.copilot.providers.embeddings.OpenAIEmbeddings._lazy_client`
- `apps.copilot.providers.embeddings.OpenAIEmbeddings.embed`
- `apps.copilot.providers.embeddings._provider`
- `apps.copilot.providers.embeddings.embed_strict`
- `apps.copilot.retriever.search_docs_tool`
- `apps.copilot.studio_graph._studio_provider`
- `apps.copilot.studio_graph.make_graph`
- `apps.copilot.tools._recall_facts`

</details>

### ml

Training benchmarks (demand + ETA), the forecast pipeline, drift watch, MLflow artifact logging and the eval runners/miner.

**53 nodes, 43 edges, 4 visited, 49 unvisited; 4 tests enter this layer.** Files: 8.

<details>
<summary>Mermaid diagram — ml (53 nodes, 43 edges)</summary>

```mermaid
flowchart LR
  subgraph ml_evals_copilot_health["ml.evals.copilot_health"]
    n0["_client"]
    n1["bucket_by_day"]
    n2["collect"]
    n3["main"]
    n4["render_digest"]
  end
  subgraph ml_evals_mine_degradations["ml.evals.mine_degradations"]
    n5["_client"]
    n6["_flatten_mined"]
    n7["cluster"]
    n8["exception_key"]
    n9["fetch_degraded"]
    n10["main"]
    n11["mine"]
    n12["promote"]
    n13["tools_from_artifact"]
  end
  subgraph ml_evals_run_copilot_eval["ml.evals.run_copilot_eval"]
    n14["log_to_mlflow"]
    n15["main"]
  end
  subgraph ml_pipelines_forecast_demand["ml.pipelines.forecast_demand"]
    n16["build_pooled_training"]
    n17["forecast_zones"]
    n18["load_zone_frames"]
    n19["local_hours_to_utc"]
    n20["main"]
    n21["store_forecasts"]
  end
  subgraph ml_training_benchmark_demand["ml.training.benchmark_demand"]
    n22["git_sha"]
    n23["lightgbm_predict"]
    n24["load_series"]
    n25["main"]
    n26["max_event_id"]
    n27["mean_of"]
    n28["prophet_predict"]
    n29["reindex_hourly"]
    n30["render_report"]
    n31["score"]
    n32["seasonal_naive_predict"]
  end
  subgraph ml_training_benchmark_eta["ml.training.benchmark_eta"]
    n33["TempModelArtifact.__init__"]
    n34["TempModelArtifact.log_and_register"]
    n35["bucket_of"]
    n36["git_sha"]
    n37["heuristic_minutes"]
    n38["hour_block"]
    n39["lightgbm_minutes"]
    n40["load_realized_deliveries"]
    n41["main"]
    n42["max_event_id"]
    n43["osrm_minutes"]
    n44["render_report"]
    n45["score"]
  end
  subgraph ml_training_drift_watch["ml.training.drift_watch"]
    n46["latest_lightgbm_metrics"]
    n47["main"]
  end
  subgraph ml_training_ml_artifacts["ml.training.ml_artifacts"]
    n48["_matplotlib"]
    n49["_safe"]
    n50["_slug"]
    n51["log_demand_artifacts"]
    n52["log_eta_artifacts"]
  end
  n3 --> n0
  n3 --> n1
  n3 --> n2
  n3 --> n4
  n7 --> n8
  n9 --> n13
  n10 --> n11
  n10 --> n12
  n11 --> n5
  n11 --> n7
  n11 --> n9
  n12 --> n6
  n15 --> n14
  n20 --> n16
  n20 --> n17
  n20 --> n18
  n20 --> n21
  n21 --> n19
  n23 --> n27
  n25 --> n22
  n25 --> n23
  n25 --> n24
  n25 --> n26
  n25 --> n28
  n25 --> n29
  n25 --> n30
  n25 --> n31
  n25 --> n32
  n41 --> n36
  n41 --> n37
  n41 --> n39
  n41 --> n40
  n41 --> n42
  n41 --> n43
  n41 --> n44
  n41 --> n45
  n47 --> n46
  n51 --> n48
  n51 --> n49
  n51 --> n50
  n52 --> n48
  n52 --> n49
  n52 --> n50
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 unvisited;
  class n1 unvisited;
  class n2 unvisited;
  class n3 unvisited;
  class n4 unvisited;
  class n5 unvisited;
  class n6 visited;
  class n7 unvisited;
  class n8 visited;
  class n9 unvisited;
  class n10 unvisited;
  class n11 unvisited;
  class n12 visited;
  class n13 unvisited;
  class n14 unvisited;
  class n15 unvisited;
  class n16 unvisited;
  class n17 unvisited;
  class n18 unvisited;
  class n19 visited;
  class n20 unvisited;
  class n21 unvisited;
  class n22 unvisited;
  class n23 unvisited;
  class n24 unvisited;
  class n25 unvisited;
  class n26 unvisited;
  class n27 unvisited;
  class n28 unvisited;
  class n29 unvisited;
  class n30 unvisited;
  class n31 unvisited;
  class n32 unvisited;
  class n33 unvisited;
  class n34 unvisited;
  class n35 unvisited;
  class n36 unvisited;
  class n37 unvisited;
  class n38 unvisited;
  class n39 unvisited;
  class n40 unvisited;
  class n41 unvisited;
  class n42 unvisited;
  class n43 unvisited;
  class n44 unvisited;
  class n45 unvisited;
  class n46 unvisited;
  class n47 unvisited;
  class n48 unvisited;
  class n49 unvisited;
  class n50 unvisited;
  class n51 unvisited;
  class n52 unvisited;
```

</details>

**Unvisited functions and why**

Only 4 of 53 functions are touched by pytest (`forecast_demand.local_hours_to_utc`, `mine_degradations.exception_key` and their small call chain). The rest of this layer runs in the `ml-bench` container or Airflow DAGs — benchmarks, forecast serving, drift watch, eval runners — and is verified by the MLflow/benchmark commands rather than by pytest tours. This is the largest runtime-tour gap in the repository.

<details>
<summary>Full unvisited list (49)</summary>

- `ml.evals.copilot_health._client`
- `ml.evals.copilot_health.bucket_by_day`
- `ml.evals.copilot_health.collect`
- `ml.evals.copilot_health.main`
- `ml.evals.copilot_health.render_digest`
- `ml.evals.mine_degradations._client`
- `ml.evals.mine_degradations.cluster`
- `ml.evals.mine_degradations.fetch_degraded`
- `ml.evals.mine_degradations.main`
- `ml.evals.mine_degradations.mine`
- `ml.evals.mine_degradations.tools_from_artifact`
- `ml.evals.run_copilot_eval.log_to_mlflow`
- `ml.evals.run_copilot_eval.main`
- `ml.pipelines.forecast_demand.build_pooled_training`
- `ml.pipelines.forecast_demand.forecast_zones`
- `ml.pipelines.forecast_demand.load_zone_frames`
- `ml.pipelines.forecast_demand.main`
- `ml.pipelines.forecast_demand.store_forecasts`
- `ml.training.benchmark_demand.git_sha`
- `ml.training.benchmark_demand.lightgbm_predict`
- `ml.training.benchmark_demand.load_series`
- `ml.training.benchmark_demand.main`
- `ml.training.benchmark_demand.max_event_id`
- `ml.training.benchmark_demand.mean_of`
- `ml.training.benchmark_demand.prophet_predict`
- `ml.training.benchmark_demand.reindex_hourly`
- `ml.training.benchmark_demand.render_report`
- `ml.training.benchmark_demand.score`
- `ml.training.benchmark_demand.seasonal_naive_predict`
- `ml.training.benchmark_eta.TempModelArtifact.__init__`
- `ml.training.benchmark_eta.TempModelArtifact.log_and_register`
- `ml.training.benchmark_eta.bucket_of`
- `ml.training.benchmark_eta.git_sha`
- `ml.training.benchmark_eta.heuristic_minutes`
- `ml.training.benchmark_eta.hour_block`
- `ml.training.benchmark_eta.lightgbm_minutes`
- `ml.training.benchmark_eta.load_realized_deliveries`
- `ml.training.benchmark_eta.main`
- `ml.training.benchmark_eta.max_event_id`
- `ml.training.benchmark_eta.osrm_minutes`
- `ml.training.benchmark_eta.render_report`
- `ml.training.benchmark_eta.score`
- `ml.training.drift_watch.latest_lightgbm_metrics`
- `ml.training.drift_watch.main`
- `ml.training.ml_artifacts._matplotlib`
- `ml.training.ml_artifacts._safe`
- `ml.training.ml_artifacts._slug`
- `ml.training.ml_artifacts.log_demand_artifacts`
- `ml.training.ml_artifacts.log_eta_artifacts`

</details>

### dashboard

The Streamlit dashboard: `app.py`, the Copilot page and the warehouse queries in `queries.py`.

**18 nodes, 7 edges, 0 visited, 18 unvisited; 0 tests enter this layer.** Files: 2.

<details>
<summary>Mermaid diagram — dashboard (18 nodes, 7 edges)</summary>

```mermaid
flowchart LR
  subgraph dashboard_app["dashboard.app"]
    n0["_daily"]
    n1["_forecast"]
    n2["_kpi"]
    n3["_nan0"]
    n4["_tenant_daily"]
    n5["_tenant_names"]
    n6["_tenants"]
    n7["_utilization"]
    n8["_zones"]
  end
  subgraph dashboard_queries["dashboard.queries"]
    n9["_read"]
    n10["daily_summary"]
    n11["demand_supply_by_zone"]
    n12["driver_utilization"]
    n13["forecast_vs_actual"]
    n14["ops_engine"]
    n15["tenant_daily"]
    n16["tenant_names"]
    n17["warehouse_engine"]
  end
  n2 --> n3
  n10 --> n9
  n11 --> n9
  n12 --> n9
  n13 --> n9
  n15 --> n9
  n16 --> n9
  classDef visited fill:#d1fae5,stroke:#047857;
  classDef unvisited fill:#ffffff,stroke:#9ca3af,stroke-dasharray:5 5;
  class n0 unvisited;
  class n1 unvisited;
  class n2 unvisited;
  class n3 unvisited;
  class n4 unvisited;
  class n5 unvisited;
  class n6 unvisited;
  class n7 unvisited;
  class n8 unvisited;
  class n9 unvisited;
  class n10 unvisited;
  class n11 unvisited;
  class n12 unvisited;
  class n13 unvisited;
  class n14 unvisited;
  class n15 unvisited;
  class n16 unvisited;
  class n17 unvisited;
```

</details>

**Unvisited functions and why**

No test imports the dashboard. All 18 functions are verified live at `http://localhost:8501` (and its Copilot page), not by the pytest suite.

<details>
<summary>Full unvisited list (18)</summary>

- `dashboard.app._daily`
- `dashboard.app._forecast`
- `dashboard.app._kpi`
- `dashboard.app._nan0`
- `dashboard.app._tenant_daily`
- `dashboard.app._tenant_names`
- `dashboard.app._tenants`
- `dashboard.app._utilization`
- `dashboard.app._zones`
- `dashboard.queries._read`
- `dashboard.queries.daily_summary`
- `dashboard.queries.demand_supply_by_zone`
- `dashboard.queries.driver_utilization`
- `dashboard.queries.forecast_vs_actual`
- `dashboard.queries.ops_engine`
- `dashboard.queries.tenant_daily`
- `dashboard.queries.tenant_names`
- `dashboard.queries.warehouse_engine`

</details>

## Non-Python boundaries (not in the call graph)

| Part | Where | Role | How it is verified |
|---|---|---|---|
| dbt models | `data/transform/` | raw → staging → `analytics.*` marts | `make dbt`, Airflow `warehouse_daily_build`, data-plane smoke in CI |
| Airflow DAGs | `dags/` | warehouse build, forecast serving, retrain+benchmark, knowledge sync, copilot evals | Airflow UI `:8081`, `make airflow-state` / `ml-state` |
| Migrations | `migrations/` | owns the ops schema | `test_migrations_parity.py`, compose `migrate` one-shot, data-plane smoke |
| Storefront HTML/JS | `docs/*.html` | customer/driver/restaurant/onboarding surfaces | inline-JS gate, live demo runbook |
| Compose stacks | `docker-compose.yml`, `docker-compose.demo.yml` | API, Postgres, Kafka, Airflow, MLflow, OSRM, observability | `docker compose ps`, demo runbook |

## Limits of this map

- **Window:** the profiler is active only during each test's `call` phase. Functions executed at import time, app startup or fixture setup (for example `create_app`, `lifespan`, `get_settings` after its first cached call) appear unvisited even though they run. This is a window question, not a coverage verdict.
- **Monkeypatches:** deliberately replaced functions (`_reverse`, `_snap`, `_fetch_geometry`, `load_from_registry`) cannot be visited by a tour; those paths are verified in their own way or remain a gap.
- **Static resolution:** edges follow same-layer imports and module/attribute calls; dynamic dispatch, callbacks and cross-layer calls are not resolved in a layer's own graph. The cross-layer flow is the diagram above.
- **Grades:** `exemplified` here means a passing test visited the function; it is not the book's full claim/determinism check.
- **ML and dashboard:** both are Python layers but mostly run outside pytest (container jobs and the live Streamlit UI). Their runtime tours need live-stack checks; the diagrams still show their static structure.
