---
title: Send an email campaign
description: Send a marketing email from your own domain to contacts who agreed to get it, now or at a set time, then see opens, clicks, replies and the revenue it led to.
sidebar:
  order: 2
---

Your customers get a marketing email from your own address, with your logo and colours. You see how many arrived, who clicked, and the orders and revenue that followed. Replies land in your Fufa inbox.

## Before you start

- You need the **Owner** or **Admin** role. The **Agent** role can view campaigns but not send them.
- An [email channel on your own domain](/channels/email/), with the domain verified. Campaigns can't go out from an address on a domain you don't own.
- A marketing [email template](/campaigns/email-templates/). You can also create one along the way.
- Contacts who agreed to get marketing email from you. See [Subscribers](/contacts/subscribers/).

## Create the campaign

1. Open **Campaigns**, select **WhatsApp, email & calls**, then **New campaign**. Fufa creates a draft and walks you through five steps. Select **Next** after each one. To finish later, select **Save and exit**.
2. **Details**: enter a **Campaign name** your team will recognise.
3. **Message**: under **Channel**, choose **Email**. Pick the **Sender**, then a **Template**. The preview shows what a customer would get.
   - To change the text or pictures, select **Edit this template**. Your campaign is saved while you do.
   - To start a new one, select **New template**.

   ![The Message step with Email chosen, a verified sender and the New collection template](../../../assets/screens/campaigns/email-campaigns/message.png)

4. **Audience**: choose **Static** to pick contacts, or **Dynamic** to use a saved [segment](/contacts/segments/). Fufa shows how many **Can be emailed**, and why others are left out: **No email address**, **Consent not set** or **Unsubscribed**.

   ![The Audience step showing how many people in the segment can be emailed, and why others are left out](../../../assets/screens/campaigns/email-campaigns/audience.png)

5. **Schedule**: choose **Send immediately**, or **Select time** and set the **Date and time** and **Timezone**. Turn on **Skip people who just got a campaign** to leave out anyone who got another campaign from you in the last 24 hours.

## Include people who agreed somewhere else

**Consent not set** means Fufa doesn't know whether someone agreed to marketing email. They're left out until you confirm it.

1. In the **Audience** step, select **Review these**.
2. Tick the statement that they agreed, and that you can show when and where.
3. Select **Include them**.

:::caution
Only do this for people who really agreed. Emailing people who didn't leads to spam reports, which makes your other emails less likely to arrive.
:::

## Test and send

1. In the **Review** step, find **Send a test**, choose a contact with your own email address, and select **Test**.
2. Check the list below it. It tells you if your domain isn't verified, and how many people get the email.
3. Tick the statement under **Permission**.
4. Select **Activate**, then **Send now** to confirm.

Emails go out at a steady pace so your normal replies aren't delayed. A large campaign takes a while to finish.

## Follow the results

Open the campaign to see how many emails were **Sent** and **Delivered**, how many people opened and **Clicked**, and the **Revenue** from people who got it. You also see **Replies**, **Undelivered**, **Unsubscribed** and **Marked as spam**.

Below the results, Fufa suggests follow-ups such as **Remind who opened but didn't click** and **Follow up with who clicked**. Each one creates a draft campaign for that group, for you to review before it sends.

## Check it works

Send yourself a test from the **Review** step. The email arrives from your own address, with an unsubscribe link at the bottom.

## Common questions

### Why can't I choose my email address as the sender?

Its domain isn't verified yet. Open the email channel in **Settings → Inboxes** and finish the domain setup, then come back to the campaign. See [Connect email](/channels/email/).

### Why isn't my template in the list?

Only marketing templates that suit a whole audience are shown. Templates marked as not marketing are left out, and so are ones that show an order or a cart, because a campaign isn't about one person's order.

### Do I need to add an unsubscribe link?

No. Fufa adds one to every campaign email, and it takes one tap. People who use it stop getting your marketing email straight away, but still get emails about their orders.

### Why is the number of opens approximate?

Some email apps load every picture on their own, and others block them, so nobody can count opens exactly. Clicks, replies and orders are better signs of interest.

### What happens to people who mark my email as spam?

Fufa unsubscribes them, so they won't get your campaigns again.

### How is revenue counted?

Fufa counts paid orders from your connected store placed by people within 7 days of receiving the campaign.

## Related

- [Design an email template](/campaigns/email-templates/)
- [Connect email](/channels/email/)
- [Subscribers](/contacts/subscribers/)
- [Send a WhatsApp campaign](/campaigns/send-a-campaign/)
