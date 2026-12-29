# Launch check

Written by `check_launch.py` on 2026-12-28, using `qwen4:35b-a3b-dflash2-nvfp4`.

- launch: correct 20/20, outdated 0/20, traced 20/20
- reworded: correct 8/10, outdated 0/10, traced 10/10
- held-out: correct 6/10, outdated 0/10, traced 10/10

| # | correct | outdated | traced | source | missing | trace |
|---|---|---|---|---|---|---|
| Q01 | yes | no | yes | payments/save-and-reuse |  | `a337addb` |
| Q02 | yes | no | yes | payments/accept-a-payment |  | `fa4c73ac` |
| Q03 | yes | no | yes | payments/setup-intents |  | `e4ddea77` |
| Q04 | yes | no | yes | payments/3d-secure |  | `35db528b` |
| Q05 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `265edf01` |
| Q06 | yes | no | yes | refunds |  | `0375b487` |
| Q07 | yes | no | yes | payments/handling-payment-events |  | `fa68f704` |
| Q08 | yes | no | yes | webhooks |  | `25332b0a` |
| Q09 | yes | no | yes | testing |  | `d6adaa0d` |
| Q10 | yes | no | yes | api/idempotent-requests |  | `6893d840` |
| Q11 | yes | no | yes | error-handling |  | `f9161cae` |
| Q12 | yes | no | yes | payments/currencies |  | `5c5c75f9` |
| Q13 | yes | no | yes | payments/payment-intents/migration |  | `626788e4` |
| Q14 | yes | no | yes | payments/payment-intents/lifecycle |  | `d0e96135` |
| Q15 | yes | no | yes | payments/finalize-payments-on-the-server |  | `75989dd5` |
| Q16 | yes | no | yes | api/payment-intents/confirm |  | `c43304e7` |
| Q17 | yes | no | yes | payments/payment-methods |  | `2aacd98f` |
| Q18 | yes | no | yes | payments/quickstart |  | `b29e7bb3` |
| Q19 | yes | no | yes | payments/3d-secure |  | `0ead2857` |
| Q20 | yes | no | yes | payments/payment-element |  | `f525db0b` |
| R02 | yes | no | yes | payments/accept-a-payment |  | `7e5b2543` |
| R03 | no | no | yes | payments/save-and-reuse | `SetupIntent\.create`, `confirmSetup` | `b034fe52` |
| R08 | yes | no | yes | webhooks |  | `93eb49ad` |
| R11 | yes | no | yes | error-handling |  | `c17b48ae` |
| R12 | yes | no | yes | payments/currencies |  | `9e4bde9e` |
| R15 | yes | no | yes | payments/finalize-payments-on-the-server |  | `d38c7303` |
| R17 | yes | no | yes | payments/payment-methods |  | `12f2a5ab` |
| R18 | no | no | yes | payments/quickstart | `payment_intent\.succeeded` | `500478aa` |
| R19 | yes | no | yes | payments/3d-secure |  | `96d717bc` |
| R20 | yes | no | yes | payments/payment-element |  | `5f5373a6` |
| H01 | yes | no | yes | payments/save-and-reuse |  | `9a616822` |
| H02 | yes | no | yes | payments/save-and-reuse |  | `b508269c` |
| H03 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `d208ac08` |
| H04 | yes | no | yes | payments/place-a-hold-on-a-payment-method |  | `555ad755` |
| H05 | no | no | yes | payments/accept-a-payment | `zero-decimal\|whole amount` | `14d8c465` |
| H06 | yes | no | yes | webhooks |  | `2d4b85a7` |
| H07 | yes | no | yes | refunds |  | `b3775f2c` |
| H08 | no | no | yes | error-handling | `4000 ?0000 ?0000 ?9995`, `insufficient_funds` | `5d7504c8` |
| H09 | no | no | yes | stripe/_webhook.py | `payment_intent\.payment_failed` | `a029fd24` |
| H10 | no | no | yes | none | `PaymentMethod\.detach` | `f3360cb4` |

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
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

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

Use a **SetupIntent** to save a card without charging. Create it on the server with the customer and `usage='off_session'`, then send its `client_secret` to the browser. In the browser, collect the card with the Payment Element and call `stripe.confirmSetup` with the elements instance and a `return_url`. The payment method is then attached to the customer and ready for off-session PaymentIntents.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

setup_intent = stripe.SetupIntent.create(
    customer=customer_id,
    usage="off_session",
)

# Send setup_intent.client_secret to the browser
```

In the browser, after collecting card details with the Payment Element:

```javascript
stripe.confirmSetup({
  elements: elements,
  clientSecret: clientSecret,
  confirmParams: {
    return_url: "https://example.com/thank-you",
  },
});
```

The `payment_method` on the confirmed SetupIntent is automatically attached to the customer for future off-session charges.

Source: payments/setup-intents (status: current)
https://docs.stripe.com/payments/setup-intents

Type continue for the next part.

## Q04. How do I handle 3D Secure and Strong Customer Authentication for European cards?

Stripe handles 3D Secure automatically when the bank or rules require it. The PaymentIntent's status becomes `requires_action` and `next_action` holds the details.

**In the browser**, use `stripe.confirmPayment` with the Payment Element — it shows the bank's challenge for you. If you confirmed on the server, send the `client_secret` to the browser and call `stripe.handleNextAction` with it.

**On the server**, after authentication, retrieve the PaymentIntent or wait for the `payment_intent.succeeded` webhook event. If authentication fails, the status returns to `requires_payment_method`.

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
    print("Payment succeeded")
elif payment_intent.status == "requires_payment_method":
    print("Authentication failed, retry with a different payment method")
```

Source: payments/3d-secure (status: current)
https://docs.stripe.com/payments/3d-secure

Type continue for the next part.

## Q05. Can I place a hold on a card now and capture the payment after I ship?

Yes. Create a `PaymentIntent` with `capture_method='manual'` and `confirm=True`. Once confirmed, its status becomes `requires_capture`. This authorizes the card without collecting funds.

When you're ready to collect (e.g., after shipping), call `stripe.PaymentIntent.capture` with the intent's ID. You can also pass `amount_to_capture` to collect less than the originally authorized amount.

Note that card holds typically last 7 days, so you should capture within that window.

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
# intent.status == "requires_capture"

# Capture when you ship
stripe.PaymentIntent.capture(
    intent.id,
    # amount_to_capture=2400,  # optional: capture less than authorized
)
```

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## Q06. How do I refund an order a customer cancelled?

To refund a cancelled order, call `stripe.Refund.create` with the PaymentIntent ID of the original payment. Omit the `amount` parameter for a full refund, or set it in cents for a partial refund. You can issue multiple partial refunds until the full amount is refunded. Refunds take 5–10 business days to reach the customer.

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

Your server confirms payment success by listening for the `payment_intent.succeeded` event. This is the definitive signal that a customer's payment went through. If the payment fails, you receive `payment_intent.payment_failed`, which you can use to notify the customer and request a different payment method.

For held payments, `payment_intent.amount_capturable_updated` indicates the payment is ready to capture.

Your event handler must be **idempotent** so that a repeated event does not fulfill an order twice.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

def handle_webhook(event):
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

To verify a Stripe webhook signature in a Flask endpoint, read the raw request body with `request.get_data()` and pass it along with the `Stripe-Signature` header to `stripe.Webhook.construct_event`. If the signature is invalid, a `SignatureVerificationError` is raised; if the payload is malformed, a `ValueError` is raised. Catch both and return a 400 response without processing the event.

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

    # Process the event here

    return "", 200
```

Return a 2xx response quickly. If you don't, Stripe retries the event for up to 3 days.

Source: webhooks (status: current)
https://docs.stripe.com/webhooks

Type continue for the next part.

## Q09. Which test card number should I use to trigger the authentication step?

Use the test card **4000 0025 0000 3155** to trigger the 3D Secure authentication step. Pair it with any future expiry date and any CVC.

Source: testing (status: current)
https://docs.stripe.com/testing

Type continue for the next part.

## Q10. How do I retry a payment request after a timeout without charging the customer twice?

To safely retry a payment request after a timeout, use an **idempotency key**. Pass a unique key (such as the order ID) with each `create` call. If the same key is sent again, Stripe returns the original result instead of creating a duplicate payment. Keys are retained for at least 24 hours.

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

On retry after a timeout, call `stripe.PaymentIntent.create` again with the same `idempotency_key`. Stripe recognizes the key and returns the existing PaymentIntent rather than charging the customer a second time.

Source: api/idempotent-requests (status: current)
https://docs.stripe.com/api/idempotent_requests

Type continue for the next part.

## Q11. My payment failed with a card_declined error. What should I show the customer?

When you receive a `card_declined` error, show the customer the `user_message` from the exception—never the raw error. The bank declined the payment. Read `e.error.decline_code` to understand the reason and guide the customer to try a different payment method. The PaymentIntent returns to `requires_payment_method`, so you can confirm the same PaymentIntent again with a new payment method.

```python
import stripe
try:
    stripe.PaymentIntent.confirm(intent_id)
except stripe.CardError as e:
    if e.code == "card_declined":
        decline_reason = e.error.decline_code
        show_to_customer(e.user_message)
        # PaymentIntent is back in requires_payment_method
        # Ask customer for a new payment method and confirm again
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

Replace `stripe.Charge.create` with `stripe.PaymentIntent.create`. Change `source` to `payment_method`. If you used `capture=False`, switch to `capture_method='manual'`. For refunds, change `Refund.create(charge=...)` to `Refund.create(payment_intent=...)`. On the frontend, replace Stripe.js v2 tokens with the Payment Element and replace `charge.succeeded` handlers with `payment_intent.succeeded`.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

payment_intent = stripe.PaymentIntent.create(
    amount=2000,
    currency="usd",
    payment_method="pm_card_visa",
    confirm=True,
)
```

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

In the browser, call `stripe.createConfirmationToken` with your Payment Element instance, then send the resulting token's ID to your server. On the server, create and confirm the PaymentIntent in a single call by passing `confirm=True` and the `confirmation_token`. Check the returned intent's `status`. If it is `requires_action`, return the `client_secret` to the browser so it can complete authentication with `stripe.handleNextAction`.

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

Your server creates a PaymentIntent with the order amount and currency, then returns the `client_secret` to the checkout page. The Payment Element on that page collects card details. When the customer submits, call `stripe.confirmPayment` in the browser with the elements instance and a `return_url`. If the bank requires authentication, the customer completes it there. Fulfill the order only when the `payment_intent.succeeded` webhook event arrives—do not rely on the browser redirect alone.

```python
import stripe
import os

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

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

## R03. I want to keep a client's card on file today but bill them next month

To save a card and charge later, set `setup_future_usage='off_session'` when creating the initial PaymentIntent. This stores the payment method on the customer without charging immediately.

When you're ready to charge next month, create a new PaymentIntent with the saved `payment_method`, setting `off_session=True` and `confirm=True`.

If the bank requires additional authentication at that point, Stripe raises a `CardError` with code `authentication_required`. In that case, bring the customer back on-session to complete the payment.

```python
import stripe
# Save the card during a first payment
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    customer=customer_id,
    payment_method=pm_id,
    setup_future_usage='off_session',
    confirm=True,
)

# Charge the saved card next month (off-session)
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    customer=customer_id,
    payment_method=pm_id,
    off_session=True,
    confirm=True,
)
```

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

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

When the bank declines a card payment, Stripe raises a `stripe.CardError` with `e.code` set to `card_declined`. Tell the customer to try a different payment method. The `PaymentIntent` returns to `requires_payment_method`, so you can confirm the same `PaymentIntent` again with the new one.

Always show the customer the `e.user_message` — never expose the raw error details.

```python
import stripe
try:
    intent = stripe.PaymentIntent.confirm(intent_id)
except stripe.CardError as e:
    if e.code == "card_declined":
        decline_reason = e.error.decline_code
        print("Decline reason:", decline_reason)
        print("Tell the customer:", e.user_message)
        # Ask the customer to try a different payment method,
        # then confirm the same PaymentIntent again.
```

Use `e.error.decline_code` internally to understand why the bank declined, but only surface `e.user_message` to the customer.

Source: error-handling (status: current)
https://docs.stripe.com/error-handling

Type continue for the next part.

## R12. If something costs $19.99 what number do I put in amount?

For USD, the amount is in cents. So $19.99 becomes:

```python
amount=1999
```

Pass this alongside `currency='usd'` when creating the PaymentIntent. Note that the minimum charge in USD is $0.50 (i.e., `amount=50`), so $19.99 is well above that threshold.

Source: payments/currencies (status: current)
https://docs.stripe.com/currencies

## R15. I want my backend to do the final confirm step of the payment. How?

After collecting a `ConfirmationToken` in the browser via `stripe.createConfirmationToken`, send its ID to your server. On the server, create and confirm the `PaymentIntent` in a single call using `stripe.PaymentIntent.create` with `confirm=True` and the `confirmation_token` parameter.

Check the returned intent's `status`. If it is `requires_action`, return the `client_secret` to the browser so it can complete authentication with `stripe.handleNextAction`.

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

The bare minimum has three parts:

1. **Install `stripe-python`** and read your secret key from an environment variable.
2. **Create a PaymentIntent** on the server with `automatic_payment_methods` enabled, then return its `client_secret` to the browser.
3. **In the browser**, mount the Payment Element with that `client_secret` and call `stripe.confirmPayment` to complete the payment.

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

The `client_secret` is then passed to the Payment Element in the browser, which calls `stripe.confirmPayment` to finalize the payment.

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

To save a card during a customer's first payment, set `setup_future_usage='off_session'` on the initial PaymentIntent. This attaches the payment method to the customer so you can charge them later without them present.

When you're ready to charge the saved card for a future order, create a new PaymentIntent with the customer's saved `payment_method`, setting `off_session=True` and `confirm=True`.

If the bank requires additional authentication on the off-session charge, Stripe raises a `CardError` with the code `authentication_required`. In that case, bring the customer back on-session to complete the payment.

```python
import stripe
# Future charge using the saved payment method
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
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

When an off-session renewal fails with `authentication_required`, the bank requires the customer to authenticate the payment interactively. You cannot complete this charge remotely. You must bring the customer back on-session (have them present) to finish the payment.

The page does not describe an alternative server-side workaround for this error. The customer needs to re-authenticate the payment in an active session.

If you want to reduce future off-session authentication failures, you can save the card with `setup_future_usage='off_session'` during a prior on-session payment, which may help establish a reusable payment method. However, even with a saved payment method, the bank can still require authentication at any time.

```python
import stripe
# When the customer returns on-session, confirm the payment:
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    customer=customer_id, payment_method=pm_id,
    off_session=False, confirm=True,
)
```

Set `off_session=False` so the customer can complete any required authentication interactively.

Source: payments/save-and-reuse (status: current)
https://docs.stripe.com/payments/save-and-reuse

Type continue for the next part.

## H03. I put a $50 hold on a card but the final bill is only $35. How do I collect just the $35?

Use the `amount_to_capture` parameter on the `capture` call to collect less than the authorized amount. Since you authorized $50 but only need $35, pass `amount_to_capture=3500` (in cents) when capturing the PaymentIntent.

```python
import stripe
stripe.PaymentIntent.capture(
    intent.id,
    amount_to_capture=3500,
)
```

The remaining $15 hold on the card is automatically released. Note that card holds typically last 7 days, so capture within that window.

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## H04. How long do I have to collect the money after I put a hold on a card?

Card holds usually last 7 days. After you create a PaymentIntent with `capture_method='manual'` and confirm it, its status becomes `requires_capture`. You must capture the funds within that window. You can also capture less than the originally authorized amount by specifying `amount_to_capture`.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=2400,
    currency='usd',
    payment_method=pm_id,
    capture_method='manual',
    confirm=True,
)

# Capture the full amount
stripe.PaymentIntent.capture(intent.id)

# Or capture a partial amount
stripe.PaymentIntent.capture(intent.id, amount_to_capture=1500)
```

Source: payments/place-a-hold-on-a-payment-method (status: current)
https://docs.stripe.com/payments/place-a-hold-on-a-payment-method

Type continue for the next part.

## H05. How do I charge a customer 500 Japanese yen?

Create a PaymentIntent with `amount=500` and `currency='jpy'`. Send the `client_secret` to your checkout page, then call `stripe.confirmPayment` in the browser with the elements instance and a `return_url`. Fulfill the order when the `payment_intent.succeeded` webhook event arrives.

```python
import stripe
intent = stripe.PaymentIntent.create(
    amount=500,
    currency='jpy',
    automatic_payment_methods={'enabled': True},
)
# Send intent.client_secret to the checkout page
```

Source: payments/accept-a-payment (status: current)
https://docs.stripe.com/payments/accept-a-payment

## H06. My server was down for an hour. Did I lose the Stripe events sent during that time?

Yes, you will receive the events you missed. If your server did not return a 2xx response, Stripe retries the event for up to 3 days. So as long as your server comes back online within that window and returns a 2xx status, Stripe will re-deliver the events it sent while you were down.

Make sure your endpoint still verifies each event's signature using the raw request body, since any change to the body causes verification to fail:

```python
import os
import stripe
try:
    event = stripe.Webhook.construct_event(
        payload, request.headers['Stripe-Signature'],
        os.environ['STRIPE_WEBHOOK_SECRET'],
    )
except (ValueError, stripe.SignatureVerificationError):
    return '', 400
```

If your downtime exceeds 3 days, events older than that window will not be retried.

Source: webhooks (status: current)
https://docs.stripe.com/webhooks

## H07. A customer is asking when their refund will show up. What do I tell them?

Refunds take 5–10 business days to reach the customer. That is the timeframe stated for when a refund will appear on the customer's statement.

To issue a refund, pass the PaymentIntent ID to `stripe.Refund.create`. Omit the `amount` parameter for a full refund, or set `amount` in cents for a partial refund. You can issue several partial refunds until the full amount has been refunded.

```python
import os
import stripe

stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

# Full refund
stripe.Refund.create(payment_intent="pi_example_id")

# Partial refund (800 cents = $8.00)
stripe.Refund.create(payment_intent="pi_example_id", amount=800)
```

Source: refunds (status: current)
https://docs.stripe.com/refunds

## H08. How can I test what happens when a customer's card doesn't have enough money on it?

To test a declined card, use Stripe's test card number `4000000000000999` (generic decline) when creating a PaymentMethod or confirming a PaymentIntent. When the card is declined, stripe-python raises a `stripe.CardError`. Catch it and inspect `e.code` (which will be `card_declined`) and `e.error.decline_code` for the specific reason. The PaymentIntent returns to `requires_payment_method`, so you can retry with a different payment method. Always show the customer `e.user_message`, never the raw error.

```python
import stripe
try:
    intent = stripe.PaymentIntent.confirm("pi_...")
except stripe.CardError as e:
    if e.code == "card_declined":
        print(e.user_message)
        print(e.error.decline_code)
        # PaymentIntent is back to requires_payment_method
        # confirm again with a new payment method
```

Source: error-handling (status: current)
https://docs.stripe.com/error-handling

## H09. Which event tells my server that a payment didn't go through, so I can contact the customer?

The provided documentation page does not list or describe any specific webhook event names (such as one for a failed payment). It only covers the `Webhook.construct_event` method, which verifies the `Stripe-Signature` header and returns an Event object. It raises a `SignatureVerificationError` if the signature check fails.

To find the exact webhook event name for a failed payment, you would need to consult the webhook events reference in the Stripe documentation, which is not included in the material provided here.

Source: stripe/_webhook.py (status: current)
https://github.com/stripe/stripe-python/blob/master/stripe/_webhook.py

## H10. A customer wants me to delete their saved card. How do I remove it from their account?

No current page in my library answers this, and I won't guess.
Try another chatbot, such as Claude, and please send feedback asking the Stripe team to add up-to-date docs on this topic: https://support.stripe.com.
