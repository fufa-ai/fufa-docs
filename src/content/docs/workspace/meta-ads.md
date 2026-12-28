---
title: Connect Meta Ads
description: Connect Meta Ads to see ad spend next to your orders, turn lead form answers into contacts, and tell Meta which leads and orders were real.
sidebar:
  order: 6
---

Your Facebook and Instagram ads are connected to Fufa. You see what you spent next to what you sold, people who fill in a lead form become contacts, and your workflows can tell Meta which leads and orders were real. Fufa reads your ads. It never changes them.

## Before you start

- To add or change an ad account, you need the **Owner**, **Admin** or **Supervisor** role. Only **Owner** and **Admin** can disconnect Meta Ads.
- A Facebook login that can use the ad account, its pixel and the Facebook page your lead forms run on.

## Connect Meta Ads

1. Go to **Settings → Integrations** and open **Meta Ads**.
2. Select **Connect Meta Ads**, sign in with Facebook and allow the access it asks for.
3. Back in Fufa, select **Add ad account**.
4. Pick the **Ad account**. Its name and currency come from Meta.
5. Under **Pixel**, pick the pixel that should receive your conversions, or leave **Don't send conversions**.
6. Under **Facebook page**, pick the page your lead forms run on, or leave **No lead forms**.
7. If you know it, enter your **Target cost per conversion**, in the ad account's currency.
8. Select **Add ad account**.

Fufa brings in the last 7 days straight away, then updates about every 3 hours. To update sooner, open the menu beside the ad account and select **Sync now**.

![Meta Ads with two ad accounts, each Active with its 7-day spend and last sync](../../../assets/screens/workspace/meta-ads/meta-ads.png)

To track another ad account, select **Add ad account** again.

## Follow up on lead forms

When someone fills in a lead form on the page you picked, Fufa finds their contact by email or phone number, or creates one. A form that asks for neither can't become a contact.

To message new leads, build a [custom workflow](/workflows/create-a-workflow/):

1. Choose the **Meta Ads** trigger **Lead received**.
2. Under **Ad Account**, pick one, or leave it empty for all of them. To limit it to one form, enter its **Instant Form ID**.
3. Add what should happen next, such as sending a WhatsApp template or assigning the lead to a teammate.

Later steps can use the person's answers to the form.

## Tell Meta which leads and orders were real

Picking a pixel doesn't send anything by itself. A workflow decides what counts, and sends it:

1. In a custom workflow, start from the event that matters, such as an order being placed.
2. Add the **Meta Ads** action **Send conversion**.
3. Pick the **Conversion Event**, such as **Purchase (Verified Order)** or **Qualified Lead (AI / CRM verified)**.
4. Leave **Conversion Value** empty to use the order total, or enter your own.

Fufa sends each order once per event. If Meta is down, Fufa keeps trying for a day. The step's **Output** in the run shows whether Meta got it, and if not, why.

:::note
For people who came from a click-to-WhatsApp ad, Meta accepts only leads, qualified leads and purchases.
:::

## Use ads in your workflows

Two more **Meta Ads** steps are there when you build a workflow:

- **Has attribution** checks whether the person or order came from an ad, and sends the run down **From Ad** or **Not Matched**. You can limit it to one kind of ad, such as click-to-WhatsApp or lead forms.
- **Sync audience** adds the contact to a Meta custom audience, or removes them. For example, take people who just bought out of an audience you're advertising to. Create the audience in Meta first.

## See how your ads are doing

1. Open **Reports** and select **New report**.
2. Under **Ads and attribution**, pick a number, such as **Ad spend**, **Cost per conversion**, **Outbound link CTR** or **Net revenue per ad spend**.
3. Split it by **Ad campaign**, **Ad set** or **Ad creative** to compare them, and save it to a dashboard.

**Net revenue per ad spend** is your store revenue for every 1 you spent on ads. Cancelled and refunded orders don't count. It covers all your store's revenue, so it can't be split by ad.

## Check it works

The ad account shows **Active** in **Settings → Integrations → Meta Ads**, with what you spent in the last 7 days and when it last synced.

## Common questions

### Can Fufa change or pause my ads?

No. Fufa only reads them. **Pause** in the menu beside an ad account stops Fufa syncing it and taking in its leads. Your ads keep running in Meta.

### Why does my ad account show Needs attention?

The last sync failed, or Fufa couldn't read a new lead. The reason is shown under the ad account. If your Facebook login lost access, select **Connect Meta Ads** and sign in again, then select **Sync now**.

### Why aren't conversions reaching Meta?

Check that the ad account has a pixel, and that a workflow with the **Send conversion** step ran. Then open that run and look at the step's **Output**. It says why nothing was sent, for example because there was no email, phone number or ad click to match.

### How does Fufa know someone came from an ad?

It reads the ad details that come with a click-to-WhatsApp chat, a lead form, a Shopify order, or a visit to a site with your Fufa live chat. Someone who saw an ad and came back later on their own isn't counted.

### Can I connect Google Ads?

Not yet. You can only connect ad accounts from Meta.

## Related

- [Build a custom workflow](/workflows/create-a-workflow/)
- [Build reports and dashboards](/reports/reports-and-dashboards/)
- [Connect your tools](/workspace/integrations/)
- [Connect WhatsApp](/channels/whatsapp/)
