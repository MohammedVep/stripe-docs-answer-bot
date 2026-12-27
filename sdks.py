"""How each official Stripe library writes the same call.

The docs library only has Python code, and small models invent method names when
they translate it. These notes come from each library's README (December 2026) and
are added to the prompt for the language the developer chose.
"""

GO_MODULE = "github.com/stripe/stripe-go/v87"

STYLES = {
    "node": """const stripe = new Stripe(process.env.STRIPE_SECRET_KEY);  // import Stripe from 'stripe';
const refund = await stripe.refunds.create({ payment_intent: intentId, amount: 800 });
await stripe.paymentIntents.capture(intentId);
const event = stripe.webhooks.constructEvent(rawBody, signatureHeader, process.env.STRIPE_WEBHOOK_SECRET);
Idempotency key, as a second argument: stripe.refunds.create({ ... }, { idempotencyKey: key })
Resources are camelCase plurals. Parameters stay snake_case.""",
    "go": """import "github.com/stripe/stripe-go/v87"
sc := stripe.NewClient(os.Getenv("STRIPE_SECRET_KEY"))
refund, err := sc.V1Refunds.Create(context.TODO(), &stripe.RefundCreateParams{PaymentIntent: stripe.String(intentID), Amount: stripe.Int64(800)})
intent, err := sc.V1PaymentIntents.Capture(context.TODO(), intentID, &stripe.PaymentIntentCaptureParams{})
event, err := webhook.ConstructEvent(payload, signatureHeader, os.Getenv("STRIPE_WEBHOOK_SECRET"))  // import "github.com/stripe/stripe-go/v87/webhook"
Idempotency key, set on the params before the call: params.SetIdempotencyKey(key)
Params types are named <Resource><Action>Params. Wrap values in stripe.String, stripe.Int64 or stripe.Bool.""",
    "ruby": """client = Stripe::StripeClient.new(ENV.fetch('STRIPE_SECRET_KEY'))
refund = client.v1.refunds.create({ payment_intent: intent_id, amount: 800 })
client.v1.payment_intents.capture(intent_id)
Idempotency key, as a second hash: client.v1.refunds.create({ ... }, { idempotency_key: key })
event = Stripe::Webhook.construct_event(payload, signature_header, ENV.fetch('STRIPE_WEBHOOK_SECRET'))""",
    "php": """$stripe = new \\Stripe\\StripeClient(getenv('STRIPE_SECRET_KEY'));
$refund = $stripe->v1->refunds->create(['payment_intent' => $intentId, 'amount' => 800]);
$stripe->v1->paymentIntents->capture($intentId, []);
Idempotency key, as a second array: $stripe->v1->refunds->create([...], ['idempotency_key' => $key]);
$event = \\Stripe\\Webhook::constructEvent($payload, $signatureHeader, getenv('STRIPE_WEBHOOK_SECRET'));""",
    "java": """StripeClient client = new StripeClient(System.getenv("STRIPE_SECRET_KEY"));
RefundCreateParams params = RefundCreateParams.builder().setPaymentIntent(intentId).setAmount(800L).build();
Refund refund = client.v1().refunds().create(params);
client.v1().paymentIntents().capture(intentId);
Idempotency key: client.v1().refunds().create(params, RequestOptions.builder().setIdempotencyKey(key).build());
Event event = Webhook.constructEvent(payload, signatureHeader, System.getenv("STRIPE_WEBHOOK_SECRET"));""",
    "csharp": """var client = new StripeClient(Environment.GetEnvironmentVariable("STRIPE_SECRET_KEY"));
var refund = client.V1.Refunds.Create(new RefundCreateOptions { PaymentIntent = intentId, Amount = 800 });
client.V1.PaymentIntents.Capture(intentId);
Idempotency key: client.V1.Refunds.Create(options, new RequestOptions { IdempotencyKey = key });
var stripeEvent = EventUtility.ConstructEvent(json, signatureHeader, Environment.GetEnvironmentVariable("STRIPE_WEBHOOK_SECRET"));""",
}

NAMES = {
    "node": "node", "nodejs": "node", "javascript": "node", "js": "node", "typescript": "node",
    "ts": "node", "go": "go", "golang": "go", "ruby": "ruby", "php": "php", "java": "java",
    "kotlin": "java", "c#": "csharp", "csharp": "csharp", ".net": "csharp", "dotnet": "csharp",
}


def style_for(language):
    """Return the call style for a language name, or None if there is no note for it."""
    name = language.lower().strip()
    return STYLES.get(NAMES.get(name) or NAMES.get(name.replace(".", "").replace(" ", "")))
