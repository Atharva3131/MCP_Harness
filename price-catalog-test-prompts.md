# Mamenta Price and Catalog Tool Test Prompts

Use these prompts in the Streamlit chat tester after starting the BFF, MCP server,
FastAPI harness, and Streamlit.

## Test data

```text
Seller ID: 5
SKU: 98765437
Marketplace ID: 36
Currency: USD
Category: Electronics
Current retail price: 438.70 USD
Current sale price: 156.31 USD
Proposed price: 450.00 USD
```

## Price tools

### 1. Get current prices

```text
Get the current retail and sale prices for SKU 98765437 for seller 5.
```

Expected tool: `get_prices`

### 2. Evaluate a proposed price

```text
Compare the current price of SKU 98765437 for seller 5 with a proposed price of 450 USD on marketplace 36. Return the amount and percentage change. Do not change the price.
```

Expected tool: `evaluate_price_change`

### 3. Update one product price

> Write operation. Use only when you are ready to modify the BFF-backed price.

```text
Update the price of SKU 98765437 for seller 5 on marketplace 36 to 450 USD. Confirm the update result and do not retry automatically.
```

Expected tool: `update_price`

### 4. Synchronize prices in bulk

> Write operation. This sends a bulk price-sync request.

```text
Synchronize this price for seller 5: SKU 98765437 should be 450 USD on marketplace 36. Confirm the sync job or response returned by the system.
```

Expected tool: `sync_prices`

## Catalog tools

### 5. Search products

```text
Search the catalog for seller 5 on marketplace 36 for SKU 98765437. Use page 0, size 10, and include all statuses. Report the raw result count.
```

Expected tool: `search_products`

### 6. Get product details

```text
Show the product details for seller 5, SKU 98765437, on marketplace 36. Use the SKU, not an internal product ID.
```

Expected tool: `get_product_details`

Expected product currently:

```text
ID: 6afca253fcb441382dc645db
Title: Durable Marble Keyboard
SKU: 98765437
```

### 7. Check catalog errors

```text
Check catalog errors for seller 5, SKU 98765437, on marketplace 36. Return the validation status and the complete error list.
```

Expected tool: `get_catalog_errors`

### 8. Get marketplace requirements

```text
Show the marketplace requirements for seller 5, marketplace 36, category Electronics. List required attributes and validation rules exactly as returned by the tool.
```

Expected tool: `get_marketplace_requirements`

### 9. Validate a product

```text
Validate product SKU 98765437 for seller 5 on marketplace 36. Return whether it is valid and list all catalog errors or missing requirements.
```

Expected tool: `validate_product`

### 10. Propose a catalog correction

> Write operation. This creates or submits a correction proposal; do not use unless the proposal action is intended.

```text
Propose a catalog correction for seller 5, SKU 98765437, on marketplace 36. First tell me what correction fields are required by the tool, then wait for my confirmation before submitting anything.
```

Expected tool: `propose_catalog_correction`

### 11. Publish a product

> Write operation. This can publish the product to the marketplace.

```text
Publish SKU 98765437 for seller 5 to marketplace 36. Confirm that I intend to publish it before calling the tool, then report the publication result.
```

Expected tool: `publish_product`

## Verification checklist

| Area | Tools to verify |
|---|---|
| Price reads | `get_prices`, `evaluate_price_change` |
| Price writes | `update_price`, `sync_prices` |
| Catalog reads | `search_products`, `get_product_details`, `get_catalog_errors`, `get_marketplace_requirements`, `validate_product` |
| Catalog writes | `propose_catalog_correction`, `publish_product` |

For every test, check the Streamlit tool trace and `logs/tool_calls.jsonl`. For
write tests, verify the returned BFF response and avoid repeating a request unless
the operation's idempotency behavior is understood.

