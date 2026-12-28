---
title: Connect a phone number
description: Connect a phone number to a Fufa inbox from your carrier's SIP trunk or a Retell account, so your AI agent answers calls and can call your customers.
sidebar:
  order: 6
---

Your AI agent answers calls to your phone number, and can call customers from it. Each call appears in the inbox as a conversation. The number belongs to an inbox, and you choose which agent handles its calls.

## Before you start

- You need the **Owner** or **Admin** role in the workspace.
- An agent that answers calls. Open the agent's **Voice** page, turn on **Answer calls**, and choose its language, voice and greeting. See [Give an agent a voice](/agents/voice/).
- A phone number on a SIP trunk from your carrier. If your workspace uses Retell, a number already in your Retell account works too.
- To see which voice provider your workspace uses, open **Settings → Workspace → General** and look under **Voice provider**.

## Add the number

1. Go to **Settings → Inboxes** and open an inbox.
2. Under **Channels**, select **Add channel**, then **Phone / Voice**.

   ![Add communication channel with WhatsApp Business, Email, Messenger (Soon), Instagram DMs, Telegram and Phone / Voice](../../../assets/screens/channels/phone/add-channel.png)

3. If your workspace uses Retell, choose **Import from SIP trunk** or **Already in Retell**. On LiveKit, the SIP trunk form opens straight away.
4. Enter the **Phone number** with its country code, such as `+14155551234`.
5. For a SIP trunk, enter the details your carrier gave you:
   - **Termination URI**: your carrier's trunk domain, such as `your-trunk.pstn.twilio.com`.
   - **Transport**: **Auto**, **UDP**, **TCP** or **TLS**, whichever your carrier asks for. FreJun accepts only TCP, and Fufa selects it for you.
   - **SIP username** and **SIP password**, if your trunk uses them.
6. Pick the **Answering agent**, and add a **Label** such as *Support line* if you like.

   ![Import from SIP trunk with the phone number, termination URI, transport, answering agent and label](../../../assets/screens/channels/phone/add-voice-number.png)

7. Select **Connect number**. Fufa shows **Voice number connected** with your number.

One inbox can hold several numbers. Add each one the same way.

## Send your carrier's calls to Fufa

Do this if your workspace uses LiveKit. Your carrier needs to know where to send calls to your number.

1. In **Settings → Inboxes**, open the number.
2. Copy the address that starts with `sip:`. If your carrier asks for the full address, use the longer one shown below it.
3. In your carrier's settings, send calls for this number to that address.

If you change the trunk at your carrier later, come back and select **Re-sync trunk**.

On Retell, Fufa sets up incoming calls when you connect the number. If calls stop arriving, select **Rebind webhook** on the number's page.

## Set how many calls it can take at once

Your carrier's plan limits how many calls your number can handle at the same time. Tell Fufa the limit so [call campaigns](/campaigns/call-campaigns/) stay within it.

1. Open the number and find **Calls at once**.
2. Enter your carrier's limit. If customers also call this number, enter a little less to leave room for them.
3. Select **Save limit**.

## Play call recordings from FreJun

If your number is on a FreJun trunk and your workspace uses LiveKit, you can play each call's recording in its conversation. The audio stays with FreJun.

1. In FreJun, open this number's SIP trunk and turn on **Recording**.
2. In Fufa, open the number, copy the address under **Call recordings**, and paste it into **Call Status URL** in FreJun.
3. Set a **Secret** on the trunk in FreJun. Enter the same value in Fufa as the **Signing secret**, with your FreJun **API key**.
4. Select **Save recording settings**. The card shows **Set up**.

## Change who answers

Open the number, choose a different **Answering agent**, and select **Save**.

![A phone number's page with its details, answering agent and SIP trunk](../../../assets/screens/channels/phone/phone-channel.png)

## Check it works

Call the number from another phone. The agent answers with the greeting you set on its **Voice** page, and the call appears in your inbox.

## Common questions

### The Answering agent list is empty. Why?

No agent answers calls yet. Open an agent, go to **Voice**, turn on **Answer calls**, choose a voice, and select **Save**. The agent then appears in the list.

### Can Fufa call customers from this number?

Yes. A [call campaign](/campaigns/call-campaigns/) calls a list or segment, and a [workflow](/workflows/create-a-workflow/) can call one contact with its voice call step. Both use the agent chosen as the number's **Answering agent**. For a SIP trunk, your carrier must allow outgoing calls.

### What format should the phone number use?

International format: a plus sign, the country code and the number, with no spaces. For example, `+919876543210` or `+14155551234`.

### Calls stopped reaching the agent. What should I check?

Check that the **Answering agent** is still active and has **Answer calls** on. Then select **Re-sync trunk** on LiveKit, or **Rebind webhook** on Retell. If you changed anything at your carrier, check that the **Termination URI**, **Transport** and SIP login still match.

### My agent answers calls but can't make them. Why?

The trunk details are the usual cause. Check the **Transport** first, because a carrier that needs TCP rejects calls sent any other way. Then check the SIP username and password, and ask your carrier whether outgoing calls are turned on for the trunk.

## Related

- [Give an agent a voice](/agents/voice/)
- [Call a list with your AI agent](/campaigns/call-campaigns/)
- [Reply from the inbox](/inbox/reply/)
