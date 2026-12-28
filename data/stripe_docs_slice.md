# Stripe payments docs slice

30 payments docs pages and 7 stripe-python module excerpts, each tagged current or older. Pulled in December 2026.

## Page manifest

| source_page | kind | status |
|---|---|---|
| payments/payment-intents | docs page | current |
| payments/accept-a-payment | docs page | current |
| payments/payment-intents/lifecycle | docs page | current |
| payments/payment-methods | docs page | current |
| payments/save-and-reuse | docs page | current |
| payments/3d-secure | docs page | current |
| strong-customer-authentication | docs page | current |
| payments/place-a-hold-on-a-payment-method | docs page | current |
| payments/finalize-payments-on-the-server | docs page | current |
| payments/payment-element | docs page | current |
| payments/quickstart | docs page | current |
| webhooks | docs page | current |
| payments/handling-payment-events | docs page | current |
| refunds | docs page | current |
| payments/setup-intents | docs page | current |
| api/idempotent-requests | docs page | current |
| error-handling | docs page | current |
| declines/codes | docs page | current |
| testing | docs page | current |
| payments/currencies | docs page | current |
| payments/payment-intents/migration | docs page | current |
| api/payment-intents/confirm | docs page | current |
| legacy/charges/create-a-charge | docs page | older |
| legacy/charges/capture-a-charge | docs page | older |
| legacy/charges/refund-a-charge | docs page | older |
| legacy/charges/tokens-and-stripe-js-v2 | docs page | older |
| legacy/charges/saving-cards-with-customers | docs page | older |
| legacy/charges/charge-webhooks | docs page | older |
| legacy/charges/charge-errors | docs page | older |
| legacy/charges/checkout-legacy | docs page | older |
| stripe/_payment_intent.py | module | current |
| stripe/_setup_intent.py | module | current |
| stripe/_payment_method.py | module | current |
| stripe/_refund.py | module | current |
| stripe/_webhook.py | module | current |
| stripe/_charge.py | module | older |
| stripe/_token.py | module | older |

Totals: 22 current docs pages, 8 older docs pages, and 7 modules (5 current, 2 older). That makes 37 sources: 27 current and 10 older.

# Docs pages (30 sections), then stripe-python modules (7 sections)

## source_page: payments/payment-intents
status: current
title: The Payment Intents API

A PaymentIntent tracks one payment from creation through checkout. It records every attempt to collect that payment. Create one PaymentIntent per order or customer session.

The PaymentIntent starts bank authentication, such as 3D Secure, when the bank asks for it. This makes it the path for card payments under Strong Customer Authentication (SCA).

```python
import os
import stripe
stripe.api_key = os.environ['STRIPE_SECRET_KEY']

intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    automatic_payment_methods={'enabled': True},
)
```

## source_page: payments/accept-a-payment
status: current
title: Accept a payment

Your server creates a PaymentIntent with the order amount and currency. It returns the PaymentIntent's client_secret to the checkout page.

The Payment Element on that page collects the card details. When the customer submits the form, call stripe.confirmPayment in the browser with the elements instance and a return_url. If the bank asks for authentication, the customer completes it there.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    automatic_payment_methods={'enabled': True},
)
# Send intent.client_secret to the checkout page
```

Fulfill the order when the payment_intent.succeeded webhook event arrives. Do not rely on the browser redirect alone.

## source_page: payments/payment-intents/lifecycle
status: current
title: How PaymentIntents work

A PaymentIntent moves through statuses: requires_payment_method, requires_confirmation, requires_action, processing, requires_capture, succeeded and canceled.

requires_action means the customer must authenticate, for example with 3D Secure. requires_capture appears only when capture_method is 'manual'.

A payment that fails returns to requires_payment_method. You can then retry it with a new payment method on the same PaymentIntent.

## source_page: payments/payment-methods
status: current
title: Payment methods

A PaymentMethod object stores a customer's payment details, such as a card. Its ID starts with pm_. You pass it to a PaymentIntent as payment_method.

To reuse a PaymentMethod, attach it to a Customer. You can attach it with a SetupIntent, or by setting setup_future_usage on a PaymentIntent.

To list the saved cards a customer has on file, call stripe.Customer.list_payment_methods with the customer ID and type='card'. stripe.PaymentMethod.list with customer and type='card' returns the same cards. Each result is a PaymentMethod you can pass to a PaymentIntent.

```python
cards = stripe.Customer.list_payment_methods(customer_id, type='card')
for card in cards.data:
    print(card.id, card.card.brand, card.card.last4)
```

In test mode, the ID pm_card_visa gives you a working Visa card.

## source_page: payments/save-and-reuse
status: current
title: Save payment details and charge them later off-session

Save a card during a first payment by setting setup_future_usage='off_session'. You can also save it without charging, using a SetupIntent.

When the customer comes back, or you bill them while they are away, create a new PaymentIntent with the saved payment_method. Set off_session=True and confirm=True.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    customer=customer_id, payment_method=pm_id,
    off_session=True, confirm=True,
)
```

If the bank still asks for authentication, Stripe raises a CardError with the code authentication_required. Bring the customer back on-session to finish the payment.

## source_page: payments/3d-secure
status: current
title: 3D Secure authentication

3D Secure is an extra step in which the cardholder confirms the payment with their bank. With PaymentIntents, Stripe requests it automatically when the bank or the rules require it.

When authentication is needed, the PaymentIntent's status is requires_action and next_action holds the details. On the web, stripe.confirmPayment with the Payment Element shows the bank's challenge for you. If you confirmed on the server, send the client_secret to the browser and call stripe.handleNextAction with it.

Afterwards, check the result on your server: retrieve the PaymentIntent or wait for the payment_intent.succeeded webhook event. If authentication fails, the status returns to requires_payment_method.

## source_page: strong-customer-authentication
status: current
title: Strong Customer Authentication

Strong Customer Authentication (SCA) is a European rule under PSD2. It requires a bank check on many online card payments in the European Economic Area.

The Payment Intents and Setup Intents APIs handle SCA. They request 3D Secure when it is needed and apply exemptions where they are allowed. The Charges API cannot handle SCA, so payments that require it fail.

## source_page: payments/place-a-hold-on-a-payment-method
status: current
title: Place a hold on a payment method

To authorize now and collect later, create the PaymentIntent with capture_method='manual'. After it is confirmed, its status is requires_capture.

Capture when the order ships. Card holds usually last 7 days. You can capture less than the authorized amount with amount_to_capture.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    payment_method=pm_id, capture_method='manual', confirm=True,
)
stripe.PaymentIntent.capture(intent.id)
```

## source_page: payments/finalize-payments-on-the-server
status: current
title: Finalize payments on the server

In this flow, the Payment Element collects details and creates a ConfirmationToken. In the browser, call stripe.createConfirmationToken with the elements instance, then send the token's ID to your server.

Your server creates and confirms the PaymentIntent in one call, passing confirm=True and confirmation_token. Check the result's status. If it is requires_action, return the client_secret so the browser can finish authentication with stripe.handleNextAction.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd', confirm=True,
    automatic_payment_methods={'enabled': True},
    confirmation_token=confirmation_token_id,
)
```

## source_page: payments/payment-element
status: current
title: Payment Element

The Payment Element is a Stripe.js UI component. It collects details for cards and other payment methods in one form.

Mount it with the PaymentIntent's client_secret, using elements.create('payment'). It handles validation, and 3D Secure when the bank asks for it. Call stripe.confirmPayment to submit.

To show each customer the right payment methods automatically at checkout, create the PaymentIntent with automatic_payment_methods={'enabled': True}. The Payment Element then shows the eligible methods, based on factors such as the customer's location, currency and amount. Turn methods on or off in the Dashboard, without code. Don't list payment methods by hand unless you need to restrict them.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    automatic_payment_methods={'enabled': True},
)
```

## source_page: payments/quickstart
status: current
title: Payments quickstart

The quickstart builds a working PaymentIntents checkout in four parts. First, install stripe-python and read the secret key from an environment variable. Second, add a server route that creates a PaymentIntent with automatic_payment_methods enabled and returns its client_secret. Third, mount the Payment Element with that client_secret and call stripe.confirmPayment. Fourth, fulfill orders from the payment_intent.succeeded webhook event.

```python
intent = stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    automatic_payment_methods={'enabled': True},
)
```

Use test mode and test cards until the flow works end to end.

## source_page: webhooks
status: current
title: Receive Stripe events in your webhook endpoint

A webhook endpoint is a URL on your server where Stripe sends events. Verify each event's signature before trusting it.

Pass the raw request body, because any change to it makes verification fail. In Flask, read it with request.get_data(). If construct_event raises SignatureVerificationError, or ValueError for an invalid payload, return a 400 response and don't handle the event.

```python
try:
    event = stripe.Webhook.construct_event(
        payload, request.headers['Stripe-Signature'],
        os.environ['STRIPE_WEBHOOK_SECRET'],
    )
except (ValueError, stripe.SignatureVerificationError):
    return '', 400
```

Return a 2xx response quickly. If you do not, Stripe retries the event for up to 3 days.

## source_page: payments/handling-payment-events
status: current
title: Handle payment events

Listen for payment_intent.succeeded to fulfill orders. Listen for payment_intent.payment_failed to tell the customer and ask for another payment method.

For held payments, payment_intent.amount_capturable_updated signals that the payment is ready to capture. Make your handler idempotent, so that a repeated event does not ship an order twice.

## source_page: refunds
status: current
title: Refunds

Refund a payment by passing its PaymentIntent ID to stripe.Refund.create. Leave out amount for a full refund. Set amount in cents for a partial refund.

```python
stripe.Refund.create(payment_intent=intent_id, amount=800)
```

You can issue several partial refunds until the whole amount is refunded. Refunds take 5-10 business days to reach the customer.

## source_page: payments/setup-intents
status: current
title: Setup Intents API

A SetupIntent saves a payment method for future payments without charging it now. It runs any authentication the bank needs at setup time.

Create it on the server with customer and usage='off_session', and send its client_secret to the browser. Collect the card with the Payment Element, then call stripe.confirmSetup in the browser with the elements instance and a return_url.

```python
setup_intent = stripe.SetupIntent.create(
    customer=customer_id, usage='off_session',
)
```

Its payment_method is then attached to the customer and ready for off-session PaymentIntents.

## source_page: api/idempotent-requests
status: current
title: Idempotent requests

An idempotency key lets you retry a request safely, without creating a second payment. Send a unique key, such as the order ID, with each create call.

```python
stripe.PaymentIntent.create(
    amount=2400, currency='usd',
    idempotency_key=f'order-{order_id}',
)
```

Keys are kept for at least 24 hours.

## source_page: error-handling
status: current
title: Error handling

stripe-python raises exceptions for failed requests. CardError means the card was declined. InvalidRequestError means a parameter was wrong. APIConnectionError means a network problem.

```python
try:
    stripe.PaymentIntent.confirm(intent_id)
except stripe.CardError as e:
    print(e.code, e.error.decline_code, e.user_message)
```

Show the customer user_message, never the raw error.

When e.code is card_declined, the bank declined the payment. Read the reason from e.error.decline_code to choose the next step, and ask the customer to try a different payment method. The PaymentIntent returns to requires_payment_method, so you can confirm the same PaymentIntent again with the new one.

## source_page: declines/codes
status: current
title: Decline codes

When a bank declines a card, the error's decline_code gives the reason. Common codes are insufficient_funds, do_not_honor, lost_card and authentication_required.

authentication_required on an off-session payment means the customer must come back and authenticate. With PaymentIntents, you recover by confirming again while the customer is present.

## source_page: testing
status: current
title: Testing

Test mode uses test keys and test cards. No real money moves.

Useful cards include:
- 4242 4242 4242 4242: succeeds without authentication.
- 4000 0025 0000 3155: requires 3D Secure.
- 4000 0000 0000 9995: declines with insufficient_funds.

Use any future expiry date and any CVC.

## source_page: payments/currencies
status: current
title: Supported currencies

When you create a PaymentIntent, send the payment amount in cents, not dollars. Amounts are integers in the currency's smallest unit. For USD, that unit is cents, so a $24.00 order is amount=2400 with currency='usd'.

Zero-decimal currencies, such as JPY, use the whole amount. The minimum charge in USD is $0.50.

## source_page: payments/payment-intents/migration
status: current
title: Migrate from Charges to PaymentIntents

Charges code that does not handle SCA should move to PaymentIntents. The main changes are:
- stripe.Charge.create becomes stripe.PaymentIntent.create.
- source becomes payment_method.
- capture=False becomes capture_method='manual'.
- Refund.create(charge=...) becomes Refund.create(payment_intent=...).

Replace Stripe.js v2 tokens with the Payment Element. Replace charge.succeeded handlers with payment_intent.succeeded.

## source_page: api/payment-intents/confirm
status: current
title: Confirm a PaymentIntent

POST /v1/payment_intents/:id/confirm attempts the payment. Its main parameters are payment_method, return_url for redirect-based methods, and off_session.

```python
stripe.PaymentIntent.confirm(
    intent_id, payment_method=pm_id,
    return_url='https://shop.local/complete',
)
```

The response's status shows whether the payment succeeded or needs action.

## source_page: legacy/charges/create-a-charge
status: older
title: Create a charge

Legacy: the Charges API does not support SCA. PaymentIntents is recommended for new integrations.

To charge a card, send the token from your checkout form as source.

```python
stripe.Charge.create(
    amount=2400, currency='usd',
    source=token, description='Candle order',
)
```

The charge succeeds or fails right away.

## source_page: legacy/charges/capture-a-charge
status: older
title: Capture a charge later

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

To take the payment now but capture it when the order ships, create the charge with capture=False. Then capture it within 7 days.

```python
charge = stripe.Charge.create(
    amount=2400, currency='usd', source=token, capture=False,
)
stripe.Charge.capture(charge.id)
```

## source_page: legacy/charges/refund-a-charge
status: older
title: Refund a charge

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

To refund part of a payment in Python, pass the charge ID and an amount in cents. Leave out amount to refund the full charge.

```python
stripe.Refund.create(charge=charge_id, amount=800)
```

## source_page: legacy/charges/tokens-and-stripe-js-v2
status: older
title: Card tokens with Stripe.js v2

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

Stripe.js v2 turns card details into a single-use token with Stripe.card.createToken. Token IDs start with tok_. Send the token to your server and pass it as source to Charge.create. Each token can be used once.

## source_page: legacy/charges/saving-cards-with-customers
status: older
title: Saving cards with customers

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

To charge a saved card, first create a Customer with the card token. To charge the customer again later, when they come back to buy, pass the customer ID instead of a token.

```python
customer = stripe.Customer.create(source=token, email=email)
stripe.Charge.create(amount=2400, currency='usd', customer=customer.id)
```

## source_page: legacy/charges/charge-webhooks
status: older
title: Charge webhooks

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

Charges integrations listen for charge.succeeded to fulfill orders. They listen for charge.failed for declines and charge.refunded for refunds. Verify each event with stripe.Webhook.construct_event.

## source_page: legacy/charges/charge-errors
status: older
title: Charge errors

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

A declined Charge.create raises a CardError. Read e.code and e.decline_code. The Charges API cannot run authentication, so declines with authentication_required cannot be completed. The customer must try another card.

## source_page: legacy/charges/checkout-legacy
status: older
title: Legacy Checkout

Legacy: the Charges API does not support SCA. PaymentIntents is recommended.

Legacy Checkout loaded checkout.js and showed a card form in a pop-up window. On submit, it posted a token to your server. Your server then created a charge with source set to that token.

## source_page: stripe/_payment_intent.py
status: current
title: stripe-python PaymentIntent class

```python
class PaymentIntent(CreateableAPIResource["PaymentIntent"],
                    UpdateableAPIResource["PaymentIntent"]):
    OBJECT_NAME = "payment_intent"

    @classmethod
    def create(cls, **params) -> "PaymentIntent":
        """Creates a PaymentIntent object. After it is created,
        attach a payment method and confirm to continue the payment."""

    @classmethod
    def confirm(cls, intent, **params) -> "PaymentIntent":
        """Confirm that your customer intends to pay with current
        or provided payment method."""

    @classmethod
    def capture(cls, intent, **params) -> "PaymentIntent":
        """Capture the funds of an existing uncaptured PaymentIntent
        when its status is requires_capture."""
```

## source_page: stripe/_setup_intent.py
status: current
title: stripe-python SetupIntent class

```python
class SetupIntent(CreateableAPIResource["SetupIntent"]):
    OBJECT_NAME = "setup_intent"

    @classmethod
    def create(cls, **params) -> "SetupIntent":
        """Creates a SetupIntent object. After you create it, attach a
        payment method and confirm it to collect any required
        permissions to charge the payment method later."""

    @classmethod
    def confirm(cls, intent, **params) -> "SetupIntent":
        """Confirm that your customer intends to set up the current
        or provided payment method."""
```

## source_page: stripe/_payment_method.py
status: current
title: stripe-python PaymentMethod class

```python
class PaymentMethod(CreateableAPIResource["PaymentMethod"]):
    OBJECT_NAME = "payment_method"

    @classmethod
    def attach(cls, payment_method, **params) -> "PaymentMethod":
        """Attaches a PaymentMethod object to a Customer. To use it
        for future payments, prefer a SetupIntent or a PaymentIntent
        with setup_future_usage."""

    @classmethod
    def detach(cls, payment_method, **params) -> "PaymentMethod":
        """Detaches a PaymentMethod object from a Customer."""
```

## source_page: stripe/_refund.py
status: current
title: stripe-python Refund class

```python
class Refund(CreateableAPIResource["Refund"]):
    OBJECT_NAME = "refund"

    @classmethod
    def create(cls, **params) -> "Refund":
        """When you create a new refund, you must specify a Charge or
        a PaymentIntent object on which to create it. Pass amount to
        refund part of the payment."""
```

## source_page: stripe/_webhook.py
status: current
title: stripe-python Webhook class

```python
class Webhook(object):
    DEFAULT_TOLERANCE = 300

    @staticmethod
    def construct_event(payload, sig_header, secret,
                        tolerance=DEFAULT_TOLERANCE, api_key=None):
        """Verify the Stripe-Signature header and return the Event.
        Raises SignatureVerificationError if the check fails."""
```

## source_page: stripe/_charge.py
status: older
title: stripe-python Charge class

```python
class Charge(CreateableAPIResource["Charge"]):
    OBJECT_NAME = "charge"

    @classmethod
    def create(cls, **params) -> "Charge":
        """This method is no longer recommended. Use the Payment
        Intents API to initiate a new payment instead."""

    @classmethod
    def capture(cls, charge, **params) -> "Charge":
        """Capture the payment of an existing, uncaptured charge
        created with the capture option set to false."""
```

## source_page: stripe/_token.py
status: older
title: stripe-python Token class

```python
class Token(CreateableAPIResource["Token"]):
    OBJECT_NAME = "token"

    @classmethod
    def create(cls, **params) -> "Token":
        """Creates a single-use token that represents a credit card's
        details. Use it in place of the card dictionary with any
        API method. Tokens can be used only once."""