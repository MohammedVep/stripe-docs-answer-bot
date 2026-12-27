# Langfuse evidence

Real questions put to the bot on 2026-12-27, using `qwen4:35b-a3b-dflash2-nvfp4`. The figures below were read back from Langfuse. `traces.json` has the full record, including every prompt and model reply.

Langfuse runs on a private machine, so the trace IDs can't be opened from here. To record a new set, run `python export_evidence.py`.

| # | question | source logged | status | time | trace |
|---|---|---|---|---|---|
| 1 | How do I take payments from my customers online orders? | [`payments/accept-a-payment`](https://docs.stripe.com/payments/accept-a-payment) | current | 12.5s | `2eadcacd` |
| 2 | continue | [`payments/quickstart`](https://docs.stripe.com/payments/quickstart) | current | 1.6s | `2bc98322` |
| 3 | how do I charge a customer's saved card when they come back to buy again? | [`payments/save-and-reuse`](https://docs.stripe.com/payments/save-and-reuse) | current | 9.7s | `d3f8a2d6` |
| 4 | how do I take the payment now but only capture it when the order ships? | [`payments/place-a-hold-on-a-payment-method`](https://docs.stripe.com/payments/place-a-hold-on-a-payment-method) | current | 11.9s | `851443ba` |
| 5 | how do I refund part of a payment in Node.js? | [`refunds`](https://docs.stripe.com/refunds) | current | 8.8s | `a5018214` |
| 6 | how do I pay out sellers with Stripe Connect? | none | none | 5.6s | `3876ec07` |
| 7 | what is the weather in Paris? | none | none | 0.4s | `787b6fe1` |

## 1. How do I take payments from my customers online orders?

Trace `2eadcacd62e7dc05821d76f2ac889c17`, 2026-12-27T16:04:53.742Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.5 | 243 / 27 |
| search-docs | 0.3 |  |
| review-pages | 7.1 | 1041 / 392 |
| write-answer | 2.0 | 348 / 161 |
| write-answer | 1.4 | 376 / 118 |
| draft-rejected | 0.0 |  |
| check-answer | 1.1 | 455 / 29 |

Pages reviewed:

| page | verdict | reason |
|---|---|---|
| `payments/accept-a-payment` | solves | Walks through the full flow of creating a PaymentIntent, collecting card details with the Payment Element, and fulfilling on webhook — exactly the task asked. |
| `payments/handling-payment-events` | helps | Covers the webhook handling step needed after accepting a payment, but does not show how to actually take the payment. |
| `payments/save-and-reuse` | reject | Focuses on saving cards for future off-session charges, not on the initial payment collection for an online order. |
| `payments/payment-intents` | helps | Explains the PaymentIntent object and shows creation code, which is a core step in accepting a payment. |
| `payments/quickstart` | solves | Provides a step-by-step guide to building a working checkout that accepts payments, directly matching the question. |
| `payments/place-a-hold-on-a-payment-method` | reject | Covers manual capture for authorizing now and collecting later, a different use case from simply taking a payment for an online order. |
| `payments/setup-intents` | reject | Covers saving a payment method for future use without charging, not the task of taking a payment for an online order. |

<details><summary>Answer</summary>

Your server creates a `PaymentIntent` with the order amount and currency, then returns the `client_secret` to your checkout page. The Payment Element on that page collects card details and confirms the PaymentIntent. Fulfill the order when the `payment_intent.succeeded` webhook event arrives.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

payment_intent = stripe.PaymentIntent.create(
    amount=2000,
    currency="usd",
)

client_secret = payment_intent.client_secret
```

Source: payments/accept-a-payment (status: current)
https://docs.stripe.com/payments/accept-a-payment

Type continue for the next part.

</details>

## 2. continue

Trace `2bc98322eaf5a8b844bf77b4d6c57dae`, 2026-12-27T16:05:06.227Z

| step | seconds | tokens in / out |
|---|---|---|
| write-answer | 1.1 | 374 / 79 |
| check-answer | 0.5 | 410 / 34 |

<details><summary>Answer</summary>

1. **Install stripe-python** and read your secret key from an environment variable.
2. **Add a server route** that creates a PaymentIntent.
3. **Mount the Payment Element** on your frontend.
4. **Handle the `payment_intent.succeeded` webhook** event on the backend.

Use test mode and test cards until the flow works end to end.

Source: payments/quickstart (status: current)
https://docs.stripe.com/payments/quickstart

Type continue for the next part.

</details>

## 3. how do I charge a customer's saved card when they come back to buy again?

Trace `d3f8a2d6ff1e701fbf18464b11907c77`, 2026-12-27T16:05:07.798Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.5 | 249 / 41 |
| search-docs | 0.2 |  |
| review-pages | 6.0 | 1205 / 365 |
| write-answer | 1.6 | 426 / 132 |
| check-answer | 1.5 | 547 / 28 |

Pages reviewed:

| page | verdict | reason |
|---|---|---|
| `payments/save-and-reuse` | solves | Shows exactly how to save a card with setup_future_usage and then charge it off-session on a repeat purchase. |
| `payments/place-a-hold-on-a-payment-method` | reject | Covers manual capture (authorize now, collect later), which is a different task from charging a saved card on a repeat purchase. |
| `refunds` | reject | Covers issuing refunds, not charging a saved card for a repeat purchase. |
| `stripe/_refund.py` | reject | SDK reference for the Refund class; unrelated to charging a saved card. |
| `stripe/_payment_intent.py` | helps | SDK reference for PaymentIntent; shows create/confirm/capture signatures but does not explain the off-session saved-card flow. |
| `stripe/_setup_intent.py` | helps | SDK reference for SetupIntent; relevant to the save-card step but does not cover the repeat-charge flow. |
| `payments/payment-intents/migration` | reject | Migration guide for moving from Charges to PaymentIntents; not about charging a saved card. |

<details><summary>Answer</summary>

To charge a saved card off-session, create a new `PaymentIntent` with the customer's saved `payment_method`, setting `off_session=True` and `confirm=True`:

```python
import stripe

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    customer=customer_id,
    payment_method=pm_id,
    off_session=True,
    confirm=True,
)
```

If the bank requires additional authentication, Stripe raises a `CardError` with the code `authentication_required`. In that case, bring the customer back on-session to complete the payment.

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

Type continue for the next part.

</details>

## 4. how do I take the payment now but only capture it when the order ships?

Trace `851443bad82a8c33fa7e482abcbaf54f`, 2026-12-27T16:05:17.485Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.6 | 248 / 32 |
| search-docs | 0.1 |  |
| review-pages | 8.0 | 1173 / 360 |
| write-answer | 1.8 | 386 / 137 |
| check-answer | 1.4 | 515 / 29 |

Pages reviewed:

| page | verdict | reason |
|---|---|---|
| `payments/place-a-hold-on-a-payment-method` | solves | Shows exactly how to authorize with capture_method='manual' and then capture later, including the code and the 7-day hold window. |
| `payments/handling-payment-events` | helps | Covers the webhook event (amount_capturable_updated) that tells you a held payment is ready to capture, which is a useful step in the workflow. |
| `payments/payment-intents/lifecycle` | helps | Explains the requires_capture status that appears after manual authorization, helping you understand the state machine. |
| `payments/accept-a-payment` | reject | Covers general payment acceptance but does not mention manual capture or authorizing now and collecting later. |
| `payments/payment-intents` | reject | Introduces the PaymentIntent API but uses automatic capture in its example and does not address manual capture. |
| `payments/save-and-reuse` | reject | About saving payment methods for future off-session charges, not about authorizing and capturing a single payment. |
| `stripe/_payment_intent.py` | helps | Shows the capture() method signature on the PaymentIntent class, confirming the API call exists but without usage guidance. |

<details><summary>Answer</summary>

To authorize a payment and capture it later, create a `PaymentIntent` with `capture_method='manual'`. Once confirmed, its status becomes `requires_capture`. When the order ships, call `capture` on the intent. You can also capture a partial amount using `amount_to_capture`. Note that card holds typically last 7 days.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    payment_method=pm_id,
    capture_method="manual",
    confirm=True,
)

# Later, when the order ships:
stripe.PaymentIntent.capture(intent.id)
```

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

</details>

## 5. how do I refund part of a payment in Node.js?

Trace `a5018214395a2bf5de09515f5c33b92d`, 2026-12-27T16:05:29.466Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.4 | 244 / 27 |
| search-docs | 0.1 |  |
| review-pages | 5.4 | 1081 / 365 |
| write-answer | 1.3 | 489 / 104 |
| check-answer | 1.6 | 572 / 46 |

Pages reviewed:

| page | verdict | reason |
|---|---|---|
| `refunds` | solves | Directly shows how to create a partial refund by passing an amount to Refund.create. |
| `stripe/_refund.py` | helps | Shows the Refund class and its create method signature, confirming the amount parameter exists for partial refunds. |
| `payments/payment-intents/migration` | reject | Covers migrating from Charges to PaymentIntents, not the task of issuing a partial refund. |
| `payments/payment-intents/lifecycle` | reject | Describes PaymentIntent statuses and lifecycle, not refunding. |
| `payments/place-a-hold-on-a-payment-method` | reject | Covers manual capture and holds, not partial refunds. |
| `stripe/_payment_intent.py` | reject | Shows the PaymentIntent class methods; does not cover refunds. |
| `api/payment-intents/confirm` | reject | Covers confirming a PaymentIntent, not refunding. |

<details><summary>Answer</summary>

Pass the `amount` parameter (in cents) along with the `payment_intent` to refund a portion of the payment.

```javascript
const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY);

const refund = await stripe.refunds.create({
  payment_intent: intentId,
  amount: 800,
});
```

You can issue several partial refunds until the full amount is refunded. Refunds take 5–10 business days to reach the customer.

Source: refunds (status: current)
https://docs.stripe.com/refunds

</details>

## 6. how do I pay out sellers with Stripe Connect?

Trace `3876ec0797d6a6dc2229cfec8ca1afd9`, 2026-12-27T16:05:38.266Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.4 | 242 / 26 |
| search-docs | 0.1 |  |
| review-pages | 5.1 | 1201 / 375 |

Pages reviewed:

| page | verdict | reason |
|---|---|---|
| `stripe/_setup_intent.py` | reject | Covers SetupIntent for saving payment methods, not paying out sellers via Connect. |
| `payments/place-a-hold-on-a-payment-method` | reject | Covers authorizing and capturing payments, not paying out sellers via Connect. |
| `payments/save-and-reuse` | reject | Covers saving and reusing payment methods for off-session charges, not paying out sellers via Connect. |
| `payments/payment-intents` | reject | Covers the PaymentIntents API for collecting payments, not paying out sellers via Connect. |
| `payments/payment-element` | reject | Covers the Payment Element UI component for collecting payments, not paying out sellers via Connect. |
| `stripe/_payment_intent.py` | reject | Covers the PaymentIntent class for collecting payments, not paying out sellers via Connect. |
| `payments/quickstart` | reject | Covers a basic payments quickstart, not paying out sellers via Stripe Connect. |

<details><summary>Answer</summary>

I can't answer that from the docs I have. No current page in my library solves it, and I won't guess.
Search https://docs.stripe.com or ask https://support.stripe.com.

</details>

## 7. what is the weather in Paris?

Trace `787b6fe1e3fcfb2762986bba66045b19`, 2026-12-27T16:05:43.916Z

| step | seconds | tokens in / out |
|---|---|---|
| triage | 0.4 | 239 / 23 |

<details><summary>Answer</summary>

This chatbot cannot help you solve your problem. It only answers questions about building with Stripe.
For anything else, try a general chatbot such as Claude, ChatGPT or Gemini.

</details>
