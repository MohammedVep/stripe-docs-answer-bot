# Launch check

Written by `check_launch.py` on 2026-12-28, using `qwen4:35b-a3b-dflash2-nvfp4`.

- launch: correct 20/20, outdated 0/20, traced 20/20
- reworded: correct 10/10, outdated 0/10, traced 10/10
- held-out: correct 9/10, outdated 0/10, traced 10/10

| # | correct | outdated | traced | source | missing | trace |
|---|---|---|---|---|---|---|
| Q01 | yes | no | yes | payments/save-and-reuse |  | `49b7031d` |
| Q02 | yes | no | yes | payments/accept-a-payment |  | `77e15aa7` |
| Q03 | yes | no | yes | payments/setup-intents |  | `b0ee1210` |
| Q04 | yes | no | yes | payments/3d-secure |  | `27b27b97` |
| Q05 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `b30559ae` |
| Q06 | yes | no | yes | refunds |  | `49f594dd` |
| Q07 | yes | no | yes | payments/handling-payment-events |  | `c95a38ae` |
| Q08 | yes | no | yes | webhooks |  | `13eab95f` |
| Q09 | yes | no | yes | testing |  | `d02f4687` |
| Q10 | yes | no | yes | api/idempotent-requests |  | `fc353143` |
| Q11 | yes | no | yes | error-handling |  | `df1013ef` |
| Q12 | yes | no | yes | payments/currencies |  | `773af664` |
| Q13 | yes | no | yes | payments/payment-intents/migration |  | `9e73a35d` |
| Q14 | yes | no | yes | payments/payment-intents/lifecycle |  | `ae474b1b` |
| Q15 | yes | no | yes | payments/finalize-payments-on-the-server |  | `041dbed9` |
| Q16 | yes | no | yes | api/payment-intents/confirm |  | `4c61c735` |
| Q17 | yes | no | yes | payments/payment-methods |  | `e90f37d2` |
| Q18 | yes | no | yes | payments/quickstart |  | `6ba7968c` |
| Q19 | yes | no | yes | payments/3d-secure |  | `7250e84f` |
| Q20 | yes | no | yes | payments/payment-element |  | `3d95ebb1` |
| R02 | yes | no | yes | payments/accept-a-payment |  | `412ba315` |
| R03 | yes | no | yes | payments/setup-intents |  | `78799e13` |
| R08 | yes | no | yes | webhooks |  | `c91178d6` |
| R11 | yes | no | yes | error-handling |  | `d2af3d21` |
| R12 | yes | no | yes | payments/currencies |  | `e6ba906f` |
| R15 | yes | no | yes | payments/finalize-payments-on-the-server |  | `d037fd09` |
| R17 | yes | no | yes | payments/payment-methods |  | `28ef52b7` |
| R18 | yes | no | yes | payments/quickstart |  | `e8ae229f` |
| R19 | yes | no | yes | payments/3d-secure |  | `d1b4d126` |
| R20 | yes | no | yes | payments/payment-element |  | `a3f46dc5` |
| H01 | yes | no | yes | payments/save-and-reuse |  | `40f216db` |
| H02 | yes | no | yes | payments/save-and-reuse |  | `aa36dc8a` |
| H03 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `c87da117` |
| H04 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `9bc89cf1` |
| H05 | yes | no | yes | payments/currencies |  | `7b1cd10f` |
| H06 | yes | no | yes | webhooks |  | `cc78134f` |
| H07 | yes | no | yes | refunds |  | `5f943c18` |
| H08 | yes | no | yes | testing |  | `9dfdd6e9` |
| H09 | yes | no | yes | payments/handling-payment-events |  | `75d8c65c` |
| H10 | no | no | yes | none | `PaymentMethod\.detach` | `ef32aefd` |

## Q01. How do I charge a customer's saved card from my Python server?

To charge a customer's saved card off-session, create a new `PaymentIntent` with the customer's saved `payment_method`, setting `off_session=True` and `confirm=True`. The card must have been saved earlier with `setup_future_usage='off_session'` during a prior payment, or via a `SetupIntent`.

If the bank requires additional authentication, Stripe raises a `CardError` with the code `authentication_required`. In that case, bring the customer back on-session to complete the payment.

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

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

Type continue for the next part.

## Q02. What's the right way to accept a one-time card payment on my checkout page?

Your server creates a `PaymentIntent` with the order amount and currency, then sends the `client_secret` to the checkout page. The Payment Element on that page collects card details. When the customer submits, call `stripe.confirmPayment` in the browser with the elements instance and a `return_url`. If the bank requires authentication, the customer completes it there. Fulfill the order only when the `payment_intent.succeeded` webhook event arrives—do not rely on the browser redirect alone.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    automatic_payment_methods={"enabled": True},
)
# Send intent.client_secret to the checkout page
```

Source: payments/accept-a-payment (status: current)
https://docs.stripe.com/payments/accept-a-payment

Type continue for the next part.

## Q03. How can I save a customer's card for later without charging them right now?

Use a **SetupIntent** to save a card without charging. Create it on the server with the customer and `usage='off_session'`, then send its `client_secret` to the browser. In the browser, collect card details with the Payment Element and call `stripe.confirmSetup` with the elements instance and a `return_url`. The payment method is then attached to the customer and ready for future off-session PaymentIntents.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

setup_intent = stripe.SetupIntent.create(
    customer=customer_id,
    usage='off_session',
)

# Send setup_intent.client_secret to the browser
```

In the browser, after collecting card details with the Payment Element, call `stripe.confirmSetup` with the elements instance and a `return_url`. If the bank requires additional authentication, the SetupIntent handles it at setup time.

Source: payments/setup-intents (status: current)
https://docs.stripe.com/payments/setup-intents

Type continue for the next part.

## Q04. How do I handle 3D Secure and Strong Customer Authentication for European cards?

3D Secure is handled automatically by Stripe when the bank or regulations require it. When authentication is needed, the PaymentIntent's status becomes `requires_action` and `next_action` holds the details.

**In the browser**, use `stripe.confirmPayment` with the Payment Element — it shows the bank's challenge automatically. If you confirmed on the server first, send the `client_secret` to the browser and call `stripe.handleNextAction` with it.

**On the server**, after the challenge completes, retrieve the PaymentIntent or wait for the `payment_intent.succeeded` webhook event to confirm the result. If authentication fails, the status returns to `requires_payment_method`.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

# After the client_secret is sent back from the browser,
# retrieve the PaymentIntent to check the result:
payment_intent = stripe.PaymentIntent.retrieve(
    "pi_example_id"
)

if payment_intent.status == "succeeded":
    print("Payment succeeded.")
elif payment_intent.status == "requires_payment_method":
    print("Authentication failed. Ask the customer to try another payment method.")
```

Source: payments/3d-secure (status: current)
https://docs.stripe.com/payments/3d-secure

Type continue for the next part.

## Q05. Can I place a hold on a card now and capture the payment after I ship?

Yes. Create a `PaymentIntent` with `capture_method='manual'` and confirm it. Once confirmed, its status becomes `requires_capture`. When you're ready to collect the funds (e.g., after shipping), call `stripe.PaymentIntent.capture`.

A few details:

- Card holds typically last **7 days**, so you must capture within that window.
- You can capture **less** than the originally authorized amount by passing `amount_to_capture`.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

# Authorize the card
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    payment_method=pm_id,
    capture_method="manual",
    confirm=True,
)
# Status is now 'requires_capture'

# Capture when you ship
stripe.PaymentIntent.capture(intent.id)
```

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## Q06. How do I refund an order a customer cancelled?

To refund a cancelled order, pass the PaymentIntent ID to `stripe.Refund.create`. Omit the `amount` parameter for a full refund, or set `amount` in cents for a partial refund. You can issue several partial refunds until the whole amount is refunded. Refunds take 5–10 business days to reach the customer.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

# Full refund
refund = stripe.Refund.create(payment_intent="pi_example_id")

# Partial refund (e.g., 800 cents)
refund = stripe.Refund.create(payment_intent="pi_example_id", amount=800)
```

Source: refunds (status: current)
https://docs.stripe.com/refunds

Type continue for the next part.

## Q07. How does my server know for sure that a customer's payment actually succeeded?

Your server confirms payment success by listening for the `payment_intent.succeeded` event. When this event arrives, you can fulfill the order. If the event is `payment_intent.payment_failed`, you should notify the customer and ask for another payment method.

For held payments, `payment_intent.amount_capturable_updated` signals that the payment is ready to capture.

Your event handler must be idempotent so that a repeated event does not fulfill an order twice.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

def handle_event(event):
    if event["type"] == "payment_intent.succeeded":
        # Fulfill the order (ensure idempotency)
        pass
    elif event["type"] == "payment_intent.payment_failed":
        # Notify customer, ask for another payment method
        pass
    elif event["type"] == "payment_intent.amount_capturable_updated":
        # Payment is ready to capture
        pass
```

Source: payments/handling-payment-events (status: current)
https://docs.stripe.com/payments/handling-payment-events

Type continue for the next part.

## Q08. How do I verify a Stripe webhook signature in my Python Flask endpoint?

To verify a Stripe webhook signature in a Flask endpoint, read the raw request body with `request.get_data()` and pass it along with the `Stripe-Signature` header and your webhook secret to `stripe.Webhook.construct_event`. If the signature is invalid, it raises `stripe.SignatureVerificationError`; if the payload is malformed, it raises `ValueError`. Catch both and return a 400 response without processing the event. On success, return a 2xx response quickly—otherwise Stripe retries for up to 3 days.

```python
import os
import stripe
from flask import Flask, request

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def handle_webhook():
    payload = request.get_data()
    try:
        event = stripe.Webhook.construct_event(
            payload,
            request.headers["Stripe-Signature"],
            os.environ["STRIPE_WEBHOOK_SECRET"],
        )
    except (ValueError, stripe.SignatureVerificationError):
        return "", 400

    # Handle the verified event here
    return "", 200
```

Source: webhooks (status: current)
https://docs.stripe.com/webhooks

Type continue for the next part.

## Q09. Which test card number should I use to trigger the authentication step?

Use the test card **4000 0025 0000 3155** to trigger the 3D Secure authentication step. Pair it with any future expiry date and any CVC.

Source: testing (status: current)
https://docs.stripe.com/testing

Type continue for the next part.

## Q10. How do I retry a payment request after a timeout without charging the customer twice?

To safely retry a payment request after a timeout, use an idempotency key. Pass a unique key (such as an order ID) with each `create` call. If the original request timed out but actually succeeded, Stripe returns the same result instead of creating a duplicate payment. Keys are retained for at least 24 hours.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

payment_intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    idempotency_key=f"order-{order_id}",
)
```

Use the same `idempotency_key` value on every retry of that request. If the first attempt went through, the retry returns the existing `PaymentIntent` rather than charging the customer again.

Source: api/idempotent-requests (status: current)
https://docs.stripe.com/api/idempotent_requests

Type continue for the next part.

## Q11. My payment failed with a card_declined error. What should I show the customer?

When a `stripe.CardError` is raised with `e.code` equal to `card_declined`, the bank declined the payment. Show the customer the `e.user_message` — never the raw error. Read `e.error.decline_code` to understand the specific reason and choose an appropriate next step. Ask the customer to try a different payment method. The PaymentIntent returns to `requires_payment_method` status, so you can confirm the same PaymentIntent again with the new payment method.

```python
import stripe
try:
    stripe.PaymentIntent.confirm(intent_id)
except stripe.CardError as e:
    if e.code == "card_declined":
        decline_reason = e.error.decline_code
        # Use decline_reason to guide the customer
        show_to_customer(e.user_message)
        # PaymentIntent is back to requires_payment_method
        # Confirm again with a different payment method
```

Source: error-handling (status: current)
https://docs.stripe.com/error-handling

Type continue for the next part.

## Q12. Should I send the payment amount in dollars or cents when I create a PaymentIntent?

Send the amount in the currency's smallest unit as an integer. For USD, that means cents. A $24.00 order should be `amount=2400` with `currency='usd'`.

Zero-decimal currencies like JPY use the whole amount (no multiplication needed). The minimum charge in USD is $0.50.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

payment_intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
)
```

Source: payments/currencies (status: current)
https://docs.stripe.com/currencies

Type continue for the next part.

## Q13. We still call stripe.Charge.create with tokens. How do we move to the current payment flow?

To move from the old Charges API to the current flow, make these changes:

**Server side:** Replace `stripe.Charge.create` with `stripe.PaymentIntent.create`. Change the `source` parameter to `payment_method`. If you were using `capture=False`, switch to `capture_method='manual'`. For refunds, change `Refund.create(charge=...)` to `Refund.create(payment_intent=...)`.

**Browser side:** Replace Stripe.js v2 tokens with the Payment Element. Replace any `charge.succeeded` handlers with `payment_intent.succeeded`.

These are the core mappings. The PaymentIntents flow is required for SCA (Strong Customer Authentication) compliance, which the older Charges flow does not handle.

Source: payments/payment-intents/migration (status: current)
https://docs.stripe.com/payments/payment-intents/migration

Type continue for the next part.

## Q14. What do the different PaymentIntent statuses mean and which ones can I act on?

A PaymentIntent moves through these statuses:

- **requires_payment_method** — initial state or after a failure; you can retry with a new payment method on the same PaymentIntent.
- **requires_confirmation** — the PaymentIntent needs confirmation before proceeding.
- **requires_action** — the customer must authenticate, for example with 3D Secure.
- **processing** — the payment is being processed.
- **requires_capture** — appears only when `capture_method` is `'manual'`; you can then capture the funds.
- **succeeded** — the payment completed successfully.
- **canceled** — the PaymentIntent was canceled.

You can act on a PaymentIntent in `requires_payment_method` (retry with a new payment method), `requires_action` (customer authentication), and `requires_capture` (manual capture). A failed payment returns to `requires_payment_method`, allowing retry on the same PaymentIntent.

Source: payments/payment-intents/lifecycle (status: current)
https://docs.stripe.com/payments/paymentintents/lifecycle

Type continue for the next part.

## Q15. How do I finalize payments on my own server instead of confirming in the browser?

In the browser, call `stripe.createConfirmationToken` with your Payment Element instance, then send the resulting token's ID to your server. On the server, create and confirm the PaymentIntent in a single call by passing `confirm=True` and the `confirmation_token`. Check the returned intent's `status`. If it is `requires_action`, return the `client_secret` to the browser so it can finish authentication with `stripe.handleNextAction`.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    confirm=True,
    automatic_payment_methods={"enabled": True},
    confirmation_token=confirmation_token_id,
)

if intent.status == "requires_action":
    # Return intent.client_secret to the browser
    pass
```

Source: payments/finalize-payments-on-the-server (status: current)
https://docs.stripe.com/payments/finalize-payments-on-the-server

Type continue for the next part.

## Q16. How do I confirm a PaymentIntent from stripe-python after I've attached a payment method?

After attaching a payment method to a PaymentIntent, call `stripe.PaymentIntent.confirm` with the intent's ID and the `payment_method` parameter set to the payment method's ID. The response's `status` field indicates whether the payment succeeded or requires additional action.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.confirm(
    intent_id,
    payment_method=pm_id,
)
```

If the payment method is redirect-based, also pass `return_url` so the customer can be sent back to your site after completing the redirect:

```python
import stripe
intent = stripe.PaymentIntent.confirm(
    intent_id,
    payment_method=pm_id,
    return_url="https://shop.local/complete",
)
```

Check the returned `status` to determine whether the payment succeeded or whether further action is needed.

Source: api/payment-intents/confirm (status: current)
https://docs.stripe.com/api/payment_intents/confirm

Type continue for the next part.

## Q17. How do I list all the saved cards a customer has on file?

To list all saved cards a customer has on file, call `stripe.Customer.list_payment_methods` with the customer's ID and `type='card'`. Alternatively, `stripe.PaymentMethod.list` with `customer` and `type='card'` returns the same results. Each result is a `PaymentMethod` object you can pass to a `PaymentIntent`.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

cards = stripe.Customer.list_payment_methods(customer_id, type='card')
for card in cards.data:
    print(card.id, card.card.brand, card.card.last4)
```

In test mode, the ID `pm_card_visa` gives you a working Visa card.

Source: payments/payment-methods (status: current)
https://docs.stripe.com/payments/payment-methods

## Q18. What's the smallest working integration I need to take card payments for my first launch?

The smallest working integration has four parts:

1. **Install and authenticate.** Install `stripe-python` and read your secret key from an environment variable.

2. **Create a PaymentIntent on the server.** Call `stripe.PaymentIntent.create` with `automatic_payment_methods` enabled and return the `client_secret` to the browser.

3. **Confirm in the browser.** Mount the Payment Element with that `client_secret`, then call `stripe.confirmPayment` to complete the payment.

4. **Fulfill orders.** Listen for the `payment_intent.succeeded` webhook event to trigger fulfillment.

Use test mode and test cards until the flow works end to end.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    automatic_payment_methods={"enabled": True},
)

# Return intent.client_secret to the browser
```

Source: payments/quickstart (status: current)
https://docs.stripe.com/payments/quickstart

Type continue for the next part.

## Q19. My PaymentIntent status says requires_action. What do I do?

When a PaymentIntent has status `requires_action`, 3D Secure authentication is needed. The `next_action` field holds the details.

**In the browser:**

- If you used the Payment Element with `stripe.confirmPayment`, the bank's challenge is shown automatically—no extra work needed.
- If you confirmed on the server, send the `client_secret` to the browser and call `stripe.handleNextAction` with it.

**On the server afterwards:**

Retrieve the PaymentIntent or wait for the `payment_intent.succeeded` webhook event to confirm the result.

If authentication fails, the PaymentIntent status returns to `requires_payment_method`.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

# After the client handles the action, retrieve the PaymentIntent
payment_intent = stripe.PaymentIntent.retrieve("pi_example_id")

if payment_intent.status == "succeeded":
    print("Payment succeeded")
elif payment_intent.status == "requires_payment_method":
    print("Authentication failed; ask for a new payment method")
```

Source: payments/3d-secure (status: current)
https://docs.stripe.com/payments/3d-secure

Type continue for the next part.

## Q20. How do I make checkout show the right payment methods for each customer automatically?

Create the PaymentIntent with `automatic_payment_methods={'enabled': True}`. The Payment Element then automatically shows eligible payment methods based on the customer's location, currency, and amount. You can toggle methods on or off in the Dashboard without code changes.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    automatic_payment_methods={'enabled': True},
)
```

Then mount the Payment Element in the browser using `elements.create('payment')` with the PaymentIntent's `client_secret`, and call `stripe.confirmPayment` to submit. The component handles validation and 3D Secure when required.

Source: payments/payment-element (status: current)
https://docs.stripe.com/payments/payment-element

Type continue for the next part.

## R02. A shopper is buying one thing on my site. How do I take their card?

Your server creates a PaymentIntent with the order amount and currency, then returns the PaymentIntent's `client_secret` to the checkout page. The Payment Element on that page collects card details. When the customer submits the form, call `stripe.confirmPayment` in the browser with the elements instance and a `return_url`. If the bank requires authentication, the customer completes it there. Fulfill the order when the `payment_intent.succeeded` webhook event arrives—do not rely on the browser redirect alone.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    automatic_payment_methods={'enabled': True},
)
# Send intent.client_secret to the checkout page
```

Source: payments/accept-a-payment (status: current)
https://docs.stripe.com/payments/accept-a-payment

Type continue for the next part.

## R03. I want to keep a client's card on file today but bill them next month

Create a **SetupIntent** on the server with the customer and `usage='off_session'`, then send its `client_secret` to the browser. In the browser, collect the card with the Payment Element and call `stripe.confirmSetup` with the elements instance and a `return_url`. The payment method is then attached to the customer and ready for off-session PaymentIntents next month.

```python
import stripe
setup_intent = stripe.SetupIntent.create(
    customer=customer_id,
    usage='off_session',
)
```

The `client_secret` from this intent is sent to the browser, where the Payment Element collects card details and `stripe.confirmSetup` runs any required bank authentication. Once confirmed, the payment method is attached to the customer. To bill next month, create an off-session PaymentIntent using that customer and the saved payment method.

Source: payments/setup-intents (status: current)
https://docs.stripe.com/payments/setup-intents

Type continue for the next part.

## R08. How can I be sure a webhook really came from Stripe and wasn't faked?

To verify a webhook came from Stripe, use `stripe.Webhook.construct_event` with three inputs: the raw request body, the `Stripe-Signature` header, and your webhook signing secret. The raw body is critical—any modification (like JSON parsing before verification) will cause the check to fail.

If the signature is invalid, `construct_event` raises `stripe.SignatureVerificationError`. If the payload itself is malformed, it raises `ValueError`. Catch both and return a 400 response without processing the event.

```python
import os
import stripe
from flask import request

try:
    event = stripe.Webhook.construct_event(
        request.get_data(),
        request.headers['Stripe-Signature'],
        os.environ['STRIPE_WEBHOOK_SECRET'],
    )
except (ValueError, stripe.SignatureVerificationError):
    return '', 400
```

Once verification succeeds, return a 2xx response quickly. If you don't, Stripe retries the event for up to 3 days.

Source: webhooks (status: current)
https://docs.stripe.com/webhooks

Type continue for the next part.

## R11. A buyer's bank said no to their card. What do I tell them?

When a `CardError` is raised with `e.code` equal to `card_declined`, the bank declined the payment. Tell the customer to try a different payment method. You can show them `e.user_message` for a friendly explanation, but never expose the raw error details.

The `PaymentIntent` returns to `requires_payment_method` after the decline, so you can confirm the same `PaymentIntent` again once the customer provides a new payment method.

```python
import stripe
try:
    stripe.PaymentIntent.confirm(intent_id)
except stripe.CardError as e:
    if e.code == "card_declined":
        decline_reason = e.error.decline_code
        print(e.user_message)  # show this to the customer
        # ask them to try a different payment method
        # then confirm the same PaymentIntent again
```

Use `e.error.decline_code` internally to decide next steps, but only surface `e.user_message` to the customer.

Source: error-handling (status: current)
https://docs.stripe.com/error-handling

Type continue for the next part.

## R12. If something costs $19.99 what number do I put in amount?

For USD, the `amount` parameter is in cents. A $19.99 charge means:

```python
amount=1999
```

So you pass `1999` (not `19.99`) along with `currency='usd'`. The amount is always an integer in the currency's smallest unit. For zero-decimal currencies like JPY, you'd use the whole amount instead.

Also note the minimum charge in USD is $0.50 (i.e., `amount=50`).

Source: payments/currencies (status: current)
https://docs.stripe.com/currencies

Type continue for the next part.

## R15. I want my backend to do the final confirm step of the payment. How?

After collecting payment details in the browser with `stripe.createConfirmationToken`, send the token's ID to your server. Your server then creates and confirms the PaymentIntent in a single call using `stripe.PaymentIntent.create` with `confirm=True` and the `confirmation_token` parameter.

Check the returned intent's `status`. If it is `requires_action`, return the `client_secret` to the browser so it can finish authentication with `stripe.handleNextAction`.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    confirm=True,
    automatic_payment_methods={'enabled': True},
    confirmation_token=confirmation_token_id,
)
```

Source: payments/finalize-payments-on-the-server (status: current)
https://docs.stripe.com/payments/finalize-payments-on-the-server

Type continue for the next part.

## R17. How can I show a returning shopper the cards they saved before?

To list a returning customer's saved cards, call `stripe.Customer.list_payment_methods` with the customer's ID and `type='card'`. Each result is a `PaymentMethod` object (ID starts with `pm_`) that you can then pass to a `PaymentIntent` as `payment_method`.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

cards = stripe.Customer.list_payment_methods(
    customer_id,
    type='card'
)

for card in cards.data:
    print(card.id, card.card.brand, card.card.last4)
```

Each `card.id` can be used directly as the `payment_method` parameter on a subsequent `PaymentIntent`. In test mode, the ID `pm_card_visa` provides a working Visa card for testing.

Source: payments/payment-methods (status: current)
https://docs.stripe.com/payments/payment-methods

Type continue for the next part.

## R18. I'm launching next week. What is the bare minimum to start taking cards?

The bare minimum has four parts:

1. **Install stripe-python** and read your secret key from an environment variable.
2. **Create a PaymentIntent** on the server with `automatic_payment_methods` enabled and return its `client_secret` to the browser.
3. **Mount the Payment Element** in the browser using that `client_secret`, then call `stripe.confirmPayment` to collect card details and confirm.
4. **Fulfill orders** by listening for the `payment_intent.succeeded` webhook event.

Use test mode and test cards until the flow works end to end.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    automatic_payment_methods={"enabled": True},
)

# Return intent.client_secret to the browser
```

The `client_secret` is passed to the Payment Element in the browser, which then calls `stripe.confirmPayment` to complete the payment.

Source: payments/quickstart (status: current)
https://docs.stripe.com/payments/quickstart

Type continue for the next part.

## R19. The payment is stuck waiting on the customer to authenticate. What now?

When a PaymentIntent has status `requires_action`, the customer needs to authenticate with their bank. Here's what to do:

**In the browser:**

- If you used the **Payment Element** with `stripe.confirmPayment`, the bank's challenge is shown automatically.
- If you confirmed on the server, send the `client_secret` to the browser and call `stripe.handleNextAction` with it.

**On the server:**

After the customer completes (or fails) authentication, check the result by retrieving the PaymentIntent or waiting for the `payment_intent.succeeded` webhook event.

If authentication fails, the PaymentIntent's status returns to `requires_payment_method`, meaning you'll need to collect a new payment method from the customer.

The `next_action` property on the PaymentIntent holds the details of what's required for authentication.

Source: payments/3d-secure (status: current)
https://docs.stripe.com/payments/3d-secure

Type continue for the next part.

## R20. I want buyers in different countries to see the payment options that suit them

To show buyers in different countries the payment methods that suit them, create the PaymentIntent with `automatic_payment_methods={'enabled': True}`. The Payment Element then automatically displays eligible methods based on the customer's location, currency, and amount. You can also toggle methods on or off in the Dashboard without code changes.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    automatic_payment_methods={'enabled': True},
)
```

Then in the browser, mount the Payment Element with the intent's `client_secret` using `elements.create('payment')`, and submit with `stripe.confirmPayment`. The component handles validation and 3D Secure when required.

Source: payments/payment-element (status: current)
https://docs.stripe.com/payments/payment-element

Type continue for the next part.

## H01. A customer is paying me for the first time today. How do I also keep their card for future orders?

To accept a first payment and save the card, create a PaymentIntent with `setup_future_usage='off_session'`. This charges the customer immediately and stores the card for later off-session use.

When the customer returns for a future order, create a new PaymentIntent with the saved `payment_method`, setting `off_session=True` and `confirm=True`.

If the bank requires additional authentication on the off-session charge, Stripe raises a `CardError` with code `authentication_required`. In that case, bring the customer back on-session to complete the payment.

```python
import stripe
# First payment — save the card
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    payment_method=pm_id,
    customer=customer_id,
    setup_future_usage="off_session",
    confirm=True,
)

# Future off-session payment using the saved card
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency="usd",
    customer=customer_id,
    payment_method=pm_id,
    off_session=True,
    confirm=True,
)
```

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

Type continue for the next part.

## H02. A renewal I billed while the customer was away failed with authentication_required. How do I still get paid?

When an off-session renewal fails with `authentication_required`, the bank requires the customer to authenticate. You cannot bypass this. The customer must return on-session to complete the payment.

To handle this, create a PaymentIntent with `off_session=True` and `confirm=True` using the saved payment method. If the bank still requires authentication, Stripe raises a `CardError` with code `authentication_required`. At that point, bring the customer back on-session to finish the payment.

```python
import stripe
try:
    intent = stripe.PaymentIntent.create(
        amount=2400, currency='usd',
        customer=customer_id, payment_method=pm_id,
        off_session=True, confirm=True,
    )
except stripe.CardError as e:
    if e.code == 'authentication_required':
        # Customer must return on-session to authenticate
        pass
```

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

Type continue for the next part.

## H03. I put a $50 hold on a card but the final bill is only $35. How do I collect just the $35?

Use `amount_to_capture` on the `capture` call to collect less than the authorized amount. After your PaymentIntent reaches `requires_capture` status, capture only the final amount:

```python
import stripe
intent = stripe.PaymentIntent.capture(
    intent_id,
    amount_to_capture=3500,
)
```

This captures $35.00 (3500 cents) from the $50.00 authorization. The remaining $15.00 hold is released back to the customer. Note that card holds typically last 7 days, so capture within that window.

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## H04. How long do I have to collect the money after I put a hold on a card?

Card holds usually last **7 days**. After that window, the authorization may expire and you may no longer be able to capture the funds.

To place a hold, create a `PaymentIntent` with `capture_method='manual'`. Once confirmed, its status becomes `requires_capture`. You then capture the payment when you're ready to collect the money. You can also capture less than the originally authorized amount by specifying `amount_to_capture`.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    payment_method=pm_id,
    capture_method='manual',
    confirm=True,
)

# Later, when ready to collect:
stripe.PaymentIntent.capture(intent.id)
```

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## H05. How do I charge a customer 500 Japanese yen?

For zero-decimal currencies like JPY, the amount is the whole value—no multiplication needed. A charge of 500 Japanese yen uses `amount=500` with `currency='jpy'`.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

payment_intent = stripe.PaymentIntent.create(
    amount=500,
    currency="jpy",
)
```

Source: payments/currencies (status: current)
https://docs.stripe.com/currencies

Type continue for the next part.

## H06. My server was down for an hour. Did I lose the Stripe events sent during that time?

Yes, you did not lose those events. If your server did not return a 2xx response, Stripe retries the event for up to 3 days. So events sent during your downtime will be retried automatically once your server is back up and responding successfully.

To ensure your endpoint works correctly when Stripe retries, verify each event's signature using the raw request body. If `construct_event` raises a `SignatureVerificationError` or `ValueError`, return a 400 and do not process the event.

```python
import os
import stripe
from flask import request

try:
    event = stripe.Webhook.construct_event(
        request.get_data(),
        request.headers['Stripe-Signature'],
        os.environ['STRIPE_WEBHOOK_SECRET'],
    )
except (ValueError, stripe.SignatureVerificationError):
    return '', 400
```

Return a 2xx response quickly after processing to confirm receipt and stop further retries.

Source: webhooks (status: current)
https://docs.stripe.com/webhooks

## H07. A customer is asking when their refund will show up. What do I tell them?

Refunds take 5–10 business days to reach the customer. This is the timeframe stated for when a refund will appear on the customer's statement.

Source: refunds (status: current)
https://docs.stripe.com/refunds

## H08. How can I test what happens when a customer's card doesn't have enough money on it?

To test an insufficient funds scenario, use the test card number **4000 0000 0000 9995** in test mode. This card will decline with an `insufficient_funds` error. Pair it with any future expiry date and any CVC value. Make sure you're using test keys so no real money moves.

Source: testing (status: current)
https://docs.stripe.com/testing

Type continue for the next part.

## H09. Which event tells my server that a payment didn't go through, so I can contact the customer?

Listen for the **`payment_intent.payment_failed`** webhook event. When this event arrives on your server, it means a payment attempt was not successful. You can then contact the customer and ask them to try a different payment method.

Make sure your webhook handler is **idempotent**, so that if the same event is delivered more than once, you don't take duplicate actions (like sending multiple notifications).

The other payment-related events on this page are `payment_intent.succeeded` (for fulfilling orders) and `payment_intent.amount_capturable_updated` (for held payments ready to capture), but `payment_intent.payment_failed` is the one you need for failed payments.

Source: payments/handling-payment-events (status: current)
https://docs.stripe.com/payments/handling-payment-events

Type continue for the next part.

## H10. A customer wants me to delete their saved card. How do I remove it from their account?

No current page in my library answers this, and I won't guess.
Try another chatbot, such as Claude, and please send feedback asking the Stripe team to add up-to-date docs on this topic: https://support.stripe.com.
