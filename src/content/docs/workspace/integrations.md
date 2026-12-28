---
title: Connect your tools
description: Connect Google Sheets and Shopflo to Fufa, so your workflows can read and add rows in a sheet, or start when a shopper browses or checks out.
sidebar:
  order: 5
video: https://youtu.be/Oqyr-sXBbPI
---

Your Fufa workflows can read from and write to your other tools. For example, a workflow can add a row to a Google Sheet for every new lead, or start when a shopper leaves a Shopflo checkout.

## Before you start

- Every role can see integrations. To see a Shopflo webhook URL, you need the **Owner**, **Admin** or **Supervisor** role.
- For Google Sheets, a Google account with access to the sheets you want to use.
- For Shopflo, access to your Shopflo dashboard.

## Connect Google Sheets

1. Go to **Settings → Integrations**.
2. On **Google Sheets**, select **Connect**.
3. Sign in with Google and allow Fufa to access your sheets.

   ![Integrations with the Google Sheets card and its Connect link](../../../assets/screens/workspace/integrations/integrations.png)

The integration shows as **Connected**. To add another Google account, open the integration and select **Add connection**.

## Connect Shopflo

If your store uses Shopflo for checkout, it can tell Fufa what shoppers do.

1. Go to **Settings → Integrations** and open **Shopflo**.
2. Select **Add connection**, enter a name, and select **Connect**.
3. Copy the **Webhook URL**.
4. In your Shopflo dashboard, go to **Webhooks**, add a webhook, paste the URL and pick your events.

The connection shows **Waiting for first event** until Shopflo sends something. Fufa accepts five events: **Collection page viewed**, **Product page viewed**, **Added to cart**, **Checkout clicked** and **Order completed**.

:::caution
Keep the webhook URL private. Anyone who has it can send events to your workspace.
:::

## Use them in a workflow

To start a workflow from Shopflo, open a [custom workflow](/workflows/create-a-workflow/), choose the Shopflo trigger, and pick your connection and the event. The panel beside it shows the last event received, so you can see which details later steps can use.

For Google Sheets, add a step to a workflow. Its actions appear:

- Get rows: fetches rows from a sheet using filters.
- Append row: adds a new row to the end of a sheet, with the values you map to each column.

## Check it works

For Google Sheets, build a short workflow that appends a row, trigger it, and open the sheet. The new row is at the bottom.

For Shopflo, open a product page in your store. The connection in **Settings → Integrations → Shopflo** shows when the last event arrived.

## Common questions

### How do I disconnect an integration?

Open it in **Settings → Integrations**, select **Manage**, and remove the connection. Confirm under **Disconnect integration?** Workflows that use it stop working.

### Can my AI agent use Google Sheets?

Not through this integration. Integrations are used by workflows. To let an agent call your own systems, add a [connector](/agents/connectors/).

### Where do I connect Meta Ads?

It's in the same list, under **Settings → Integrations**, and has its own page here: [Connect Meta Ads](/workspace/meta-ads/).

### Where is Shopify?

Stores are connected under **Settings → Ecommerce**, not here. See [Connect Shopify](/commerce/shopify/).

## Related

- [Connect Meta Ads](/workspace/meta-ads/)
- [Build a custom workflow](/workflows/create-a-workflow/)
- [Connect your own APIs to an agent](/agents/connectors/)
- [Connect Shopify](/commerce/shopify/)
