---
title: Give an agent a voice
description: Let an AI agent answer calls on your phone number and website, choose its language, voice and greeting, and listen to voice samples before you pick one.
sidebar:
  order: 3
---

Your AI agent answers calls on your phone numbers and your website. It speaks in the voice and language you choose, greets callers with your words, and uses the same instructions and knowledge as it does in chat.

## Before you start

- You need the **Owner**, **Admin** or **Supervisor** role to change an agent.
- An agent. See [Create an agent](/agents/create-an-agent/).
- A phone number or a website chat to take the calls. You can connect it afterwards.

## Turn on calls

1. Open **AI Agents**, choose the agent, and go to **Voice**.
2. Under **Voice calls**, turn on **Answer calls**.
3. Under **Speech**, choose the **Language** the agent speaks and listens in.
4. Select **Voice** to open **Choose a voice**. Search, filter the list, and play a sample to hear each voice.
5. Under **Greeting**, write what the agent says first when a call connects, such as *Hi! How can I help you today?*
6. Select **Save**. Fufa shows **Voice settings saved**.

   ![The agent's Voice page with Voice calls, Speech and Greeting](../../../assets/screens/agents/voice/voice.png)

If you change the language later, check the voice too. Fufa tells you when the current voice doesn't speak the new language.

## Choose where it takes calls

- **On a phone number**: go to **Settings → Inboxes**, add a **Phone / Voice** channel, and choose this agent as the **Answering agent**. See [Connect a phone number](/channels/phone/).
- **On your website**: open your live chat in **Settings → Inboxes**, go to **Access & leads**, and turn on **Allow voice calls**. Visitors then see a call button in the chat. See [Add live chat](/channels/live-chat/#let-visitors-call-from-the-chat).

The agent can also call people, in a [call campaign](/campaigns/call-campaigns/) or from a [workflow](/workflows/create-a-workflow/).

## Change the voice provider

A voice provider runs your calls and sets which languages and voices you can choose. It's set once for the whole workspace, in **Settings → Workspace → General** under **Voice provider**.

:::caution
Switching provider affects every agent and number. Phone numbers set up on the old provider stop answering after their agents are next saved, and each agent needs a new voice picked on its **Voice** page.
:::

If **LiveKit** can't be selected, it isn't available on your workspace yet. Contact the Fufa team to ask about it.

## Check it works

Call your number, or start a call from the chat on your website. The agent answers with your greeting, in the voice you chose.

## Common questions

### Does the voice agent know the same things as the chat agent?

Yes. It's the same agent, with the same instructions, **Data Sources** and tools. Only how it speaks is set on the **Voice** page.

### Which languages can my agent speak?

The **Language** list shows what your voice provider offers. On LiveKit, that's Hindi, English (India), Marathi, Gujarati, Telugu and Bengali. Retell has its own list.

### Why isn't my agent in the Answering agent list?

It doesn't answer calls yet. Open the agent's **Voice** page, turn on **Answer calls**, choose a voice, and select **Save**.

### What does "Let Retell run the AI model" do?

Replies start a little faster, and Retell calls Fufa only when the agent needs to do something. It's under **Advanced**, and isn't shown on LiveKit. Leave it off if you want to use the agent in [call campaigns](/campaigns/call-campaigns/), which can't run with it on.

### What do calls cost?

Calls are charged by the minute from your workspace's balance. See [Billing and balance](/workspace/billing/).

## Related

- [Connect a phone number](/channels/phone/)
- [Call a list with your AI agent](/campaigns/call-campaigns/)
- [Create an agent](/agents/create-an-agent/)
