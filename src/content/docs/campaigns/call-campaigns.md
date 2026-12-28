---
title: Call a list with your AI agent
description: Have your AI agent call a list or segment, ask your questions, and mark who is a qualified lead, within the calling hours and spending limit you set.
sidebar:
  order: 3
---

Your AI agent calls everyone on a list, talks to them about what you asked, and marks who is a good lead. You see who answered, what each person said, and who wants a callback, and you never spend more than the limit you set.

## Before you start

- You need the **Owner** or **Admin** role. The **Agent** role can view campaigns but not run them.
- A [connected phone number](/channels/phone/) that can make outgoing calls.
- An agent with **Answer calls** turned on, set as the number's **Answering agent**. That agent makes the calls. See [Give an agent a voice](/agents/voice/).
- Money in your workspace's balance. Calls are charged by the minute. See [Billing and balance](/workspace/billing/).
- For marketing calls, people who agreed to get them. Check the rules on marketing and automated calls in your customers' countries first.

## Write the call

1. Open **Campaigns**, select **WhatsApp, email & calls**, then **New campaign**. Fufa creates a draft and walks you through six steps. Select **Next** after each one.
2. **Details**: enter a **Campaign name** your team will recognise.
3. **Call**: under **Channel**, choose **Calls**. Then under **Who is calling**, choose the number to **Call from**.
4. Choose the **Reason for the call**:
   - **Marketing** calls only people who agreed to marketing calls.
   - **Service** is for calls about an order or an account they already have. It also reaches people who never told you yes or no.
5. Under **What to say**, write the **Goal**: why the agent is calling, and what it should find out or offer.
6. Write the **Opening line**, the first thing the agent says. Say who is calling and that it's an AI. You can add details such as the person's name.

   ![The Call step with the reason for the call, the goal and the opening line filled in](../../../assets/screens/campaigns/call-campaigns/call.png)

## Choose what makes a good lead

In the **Qualify** step, make sure **Qualify leads** is on, and write yes or no questions, such as *Are you planning to buy this month?* Two to four questions work best on a call.

Mark each question **Must be yes** or **Good to know**. When a call ends, Fufa saves the result on the contact as **Lead status**:

| Lead status | When |
| --- | --- |
| **Qualified** | They said yes to every **Must be yes** question. |
| **Need more info** | They didn't answer one of those questions. |
| **Not qualified** | They said no to one of them. |

People who didn't pick up, or whose voicemail answered, aren't marked.

For qualified people, you can also add a tag and assign the conversation to a teammate, or to the team in turns. To collect other details on the call, such as a budget or a city, add them under **Also find out**.

![The Qualify step with two questions, one set to Must be yes and one to Good to know](../../../assets/screens/campaigns/call-campaigns/qualify.png)

## Choose who to call

In the **Audience** step, choose **Pick contacts** to choose people yourself, or **Saved segment** to use a [segment](/contacts/segments/). Fufa shows how many **Can be called**, and why others are left out: **Haven't agreed to calls**, **No phone number** or **Asked us not to call**.

![The Audience step showing that 3 of 6 people will get a call, and why the others are left out](../../../assets/screens/campaigns/call-campaigns/audience.png)

If people agreed to marketing calls somewhere else, such as on a paper form, select **Review these**, tick the statement, and select **Include them**. Do this only if you can show when and where they agreed. People who asked you not to call are never included.

## Set the hours and the limit

In the **Hours** step:

- **Start**: **Now**, or **Schedule** a date and time.
- **Calling hours**: the hours and days people may be called, in each person's own time zone. The default is 10:00 to 19:00, Monday to Friday.
- **No answer**: how many times to try again, and how long to wait between tries. Fufa doesn't call back after a voicemail or a finished call.
- **Calls at the same time**: how many calls run at once, from 1 to 20. If you set [Calls at once](/channels/phone/#set-how-many-calls-it-can-take-at-once) on the number, the campaign stays within that too.
- **Stop after spending**: the most this campaign may spend on calls. You must set one.

![The Hours step with the start, calling hours, days and tries after no answer](../../../assets/screens/campaigns/call-campaigns/hours.png)

## Hear it, then start

1. In the **Review** step, enter your own number on the **Call me** card and select **Call me now**. The agent calls you as it would a customer. Test calls are charged, but they don't count in the results.
2. Check the **Summary**. Select the pencil on a line to change it.

   ![The Review step with the Call me card and the campaign summary](../../../assets/screens/campaigns/call-campaigns/review.png)

3. Tick the statement under **Permission**.
4. Select **Activate**, then **Activate** again to confirm.

## Follow the calls

While the campaign runs, its page shows how many people are done, what you've spent, who is **On a call now** and who **Just finished**. Use **Pause** and **Resume** at any time. Calls in progress finish first.

![A call campaign's page with 3 of 4 people done, what it spent, and the result of each finished call](../../../assets/screens/campaigns/call-campaigns/results.png)

Afterwards, the results show how many people were **Called**, **Answered**, **Had a conversation** and were **Qualified**, with how many want a callback. Select a number to see the people behind it.

Select a person to open their call: their answers with what they said, a summary and the transcript, plus the recording if there is one. If the result is wrong, select **Change**. Select **Open conversation** to carry on in the inbox.

Under **What's next**, Fufa suggests what to do with each group, such as calling back people who asked for it, or sending a WhatsApp message to people who need more info. Messages start as a draft campaign for you to review.

To get everyone in a spreadsheet, select **Download**.

## Check it works

Use **Call me now** in the **Review** step. Your phone rings, and the agent starts with your opening line and asks your questions.

## Common questions

### Why are fewer people called than are in my list?

Fufa leaves out people with no phone number, people who asked not to be called, and, for **Marketing** calls, people who haven't agreed. It also skips someone when it can't tell their time zone and no hour is sure to be reasonable for them. The **Audience** step shows the numbers before you start.

### The campaign says Calling stopped. What do I do?

The page tells you why, such as an empty balance, a number with no agent, or calls that keep failing. Fix that, then select **Resume** to carry on with the people who are left. If the campaign reached its spending limit, select **Raise limit** instead.

### What does "Making fewer calls at once" mean?

Your phone provider refused some calls, which often means too many were running at the same time. Fufa slows down and calls those people again in a few minutes. To avoid it, set **Calls at once** on the phone number to your provider's limit.

### What if someone asks not to be called again?

The agent notes it during the call, and no campaign will call them after that. You can also do it yourself: open the contact and choose **Don't call**. Choose **Allow calls again** to undo it.

### When do results appear?

Up to a minute after each call ends. Fufa reads the conversation, then fills in the answers, the summary and the lead status.

### Why can't I use my agent for a call campaign?

It needs **Answer calls** turned on, and it must be the **Answering agent** on the number you call from. On Retell, **Let Retell run the AI model** must also be off. You'll find it under **Advanced** on the agent's **Voice** page.

## Related

- [Connect a phone number](/channels/phone/)
- [Give an agent a voice](/agents/voice/)
- [Group contacts into segments](/contacts/segments/)
- [Send an email campaign](/campaigns/email-campaigns/)
