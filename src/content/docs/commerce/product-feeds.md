---
title: Recommend products with a feed
description: Decide which products Fufa recommends after a purchase, with rules based on what the customer bought or one fixed list, for cross-sell and upsell messages.
sidebar:
  order: 5
---

You decide what customers are offered after they buy, such as honey after ghee or a toner after a face wash. [AI messages](/workflows/ai-messages/) for cross-sell and upsell pick products from your feed.

## Before you start

- You need the **Owner**, **Admin** or **Supervisor** role. Only **Owner** and **Admin** can delete a feed.
- A connected store with products: [Shopify](/commerce/shopify/), [WooCommerce](/commerce/woocommerce/) or [Magento](/commerce/magento/).

To recommend the same product again, you don't need a feed. **Same products they bought** is built in, and suits things people run out of.

## Create a feed

1. Open **Commerce → Product feeds** and select **New feed**.
2. Enter a **Name**, such as *After skincare*.
3. Choose the **Type**:
   - **Rules** recommends different products depending on what they bought.
   - **A fixed list** recommends the same products after every purchase.
4. For **A fixed list**, add products or collections under **Recommend**.
5. For **Rules**, add products or collections under **They bought any of**, then what to offer under **Recommend**. Add more rules if you need them. The last part says what happens when no rule fits: **Shopify recommendations**, **These products**, or **Nothing (send no recommendation)**.
6. Under **Show first**, choose which products come first: **In the order I picked**, **Newest first**, **Highest value first** or **Random**.

   ![New product feed with a rule, what happens when no rule fits, and Show first](../../../assets/screens/commerce/product-feeds/new-feed.png)

7. Select **Create feed**.

## Use it in a message

In an [AI message](/workflows/ai-messages/) step, set the **Use case** to **Cross-sell** or **Upsell**, then pick your feed under **Products to recommend**. You can also create a feed from there.

## Check it works

The feed appears in **Commerce → Product feeds**, marked **Rules** or **Fixed list**. After you publish a workflow that uses it, place a test order with a product from one of your rules, and check what the message recommends.

## Common questions

### How many products does a message recommend?

From two to four, so the message stays short.

### Why does Shopify recommendations send nothing?

It needs your store's Storefront access. Without it, nothing is recommended. Choose **These products** instead to always offer something.

### Can I use one feed in several workflows?

Yes. When you change the feed, every step that uses it changes too.

## Related

- [Send AI-written product messages](/workflows/ai-messages/)
- [Catalog, orders and carts](/commerce/catalog/)
- [Connect Shopify](/commerce/shopify/)
