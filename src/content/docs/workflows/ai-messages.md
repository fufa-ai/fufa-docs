---
title: Send AI-written product messages
description: Have Fufa write a WhatsApp message for each of your products, check and approve them, then send each customer the one for what they left or bought.
sidebar:
  order: 4
---

Each customer gets a WhatsApp message about the exact product they left behind or bought, instead of the same reminder for everyone. Fufa writes the messages from your product details, reviews or Instagram posts. You check them before they go to WhatsApp for approval.

Fufa writes only while you set the step up. When a workflow runs, it sends a message you've already approved.

## Before you start

- You need the **Owner**, **Admin** or **Supervisor** role.
- A [connected store](/commerce/shopify/) and a [connected WhatsApp number](/channels/whatsapp/).
- An approved [WhatsApp template](/campaigns/whatsapp-templates/) to send when a product has no message yet.
- For cross-sell and upsell with your own rules, a [product feed](/commerce/product-feeds/).

## Add the step

1. Open a [custom workflow](/workflows/create-a-workflow/) that starts from a cart or an order, such as **Cart abandoned** or **Order created**.
2. Add the **AI message** step and open its settings.
3. If you have more than one store, pick the store. Then select **Set up messages**.

The AI message page opens, with your settings on the left and the messages on the right.

## Choose what Fufa writes

1. Under **Use case**, choose **Abandoned checkout**, **Cross-sell** or **Upsell**.
2. Choose the **WhatsApp number** that sends the messages.
3. Under **Products and collections**, add up to 100 products. You can also add up to 20 collections. A collection's message is sent for any product in it that doesn't have its own.
4. Under **Write from**, choose what Fufa reads: **Product details**, **Customer reviews** or **Instagram**. For cross-sell and upsell, choose a [product feed](/commerce/product-feeds/) under **Products to recommend**.
5. Pick a **Content type**, such as **Top benefits** or **Customer quotes**.
6. Choose the **Template type**: **Image + text**, **Text only**, **Product carousel** or **Video + text**. A video comes from an Instagram reel [linked to the product](/commerce/instagram-media/).
7. Set the **Tone**, the **Message structure**, up to two **Buttons**, and a **Discount** code if you have one. Under **Custom instructions**, add anything Fufa must follow.

## Check and submit the messages

1. Select **Write samples** to see the first few products. Change the settings until you like the tone.
2. Select **Write** in the header to write the rest.
3. Each product gets three versions. Pick the one you like, edit it, or rewrite it.

   ![An AI message with three versions for the Olive Green Jacket, the third one picked](../../../assets/screens/workflows/ai-messages/messages.png)

4. Select **Submit to WhatsApp**. Each message becomes a WhatsApp template, and Meta reviews it.

The tabs show where each message is: **Ready**, **In review**, **Live**, or **Needs you** when WhatsApp rejected it.

## Set a fallback and publish

1. Go back to the workflow and open the **AI message** step.
2. Under **Fallback template**, pick an approved template. Customers get it when their product has no approved message yet.
3. Connect the next steps. **Sent** and **Couldn't send** each have their own path.
4. Select **Publish**.

## Check it works

Abandon a cart in your store with your own phone number and a product that is **Live**. When the workflow runs, you get that product's message on WhatsApp. **Workflows → All Runs** shows the run.

## Common questions

### Why did a customer get the fallback template?

Their product had no approved message. It wasn't in the step, or its message is still **In review** or was rejected. Open the messages and check the product's status.

### What happens when I change the settings later?

Approved messages keep sending. The ones written for your old settings are marked **Old settings**, and you can rewrite and submit them when you're ready.

### Does each product use one of my WhatsApp templates?

Yes. Every message is its own template on your WhatsApp account, and Meta limits how many you can have. The limit is 250 until your business is verified with Meta, and higher after that. Start with your best sellers.

### Can I write about products from Instagram?

Yes, if your plan includes Instagram media. Choose **Instagram** under **Write from**. Fufa uses the posts and reels you've [linked to each product](/commerce/instagram-media/).

## Related

- [Build a custom workflow](/workflows/create-a-workflow/)
- [Recommend products with a feed](/commerce/product-feeds/)
- [Link Instagram posts to products](/commerce/instagram-media/)
- [Create a WhatsApp template](/campaigns/whatsapp-templates/)
