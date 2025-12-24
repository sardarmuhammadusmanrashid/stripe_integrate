from django.shortcuts import render,redirect
from .models import TrafficImage
from django.contrib import messages
from django.http import JsonResponse,HttpResponse
# Create your views here.
from django.views.decorators.csrf import csrf_exempt

def home(request):
    return render(request, 'home.html')
def images_rank(request):
    if request.method == 'POST':
        product_name = request.POST.get('product_name')
        image_url = request.POST.get('image_url')
        TrafficImage.objects.create(product_name=product_name, image_url=image_url,users=request.user)
        messages.success(request, 'Image submitted successfully.')
        return redirect('/api/images')
    images = TrafficImage.objects.select_related('users').all().order_by('-id')
    context = {'images': images}

    return render(request, 'images.html', context=context)
# services/stripe_service.py
import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_stripe_customer(user):
    customer = stripe.Customer.create(
        email=user.email,
        metadata={"user_id": user.id}
    )
    return customer.id

@csrf_exempt
def start_product(request,product_id):
    user = request.user
    price_id = settings.PRICE_ID
    customer = create_stripe_customer(user)
    user_data = TrafficImage.objects.filter(id=product_id).first()
    session = stripe.checkout.Session.create(
        mode="payment",
        customer=customer,
        payment_method_types=["card"],
        line_items=[{
            "price": price_id,
            "quantity": 1
        }],
        success_url="https://3b8420825dcb.ngrok-free.app/api/home",
        cancel_url="https://3b8420825dcb.ngrok-free.app/api/home",
        metadata={
            "user_id": str(user.id),
            "product_id": str(product_id)
        }
    )
    return redirect(session.url)
    # return JsonResponse({"checkout_url": session.url})


def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('/account/login')

@csrf_exempt
def webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        # Invalid payload
        return HttpResponse(status=400)
    except Exception as e:
        # Invalid signature
        print(f"Webhook signature verification failed: {e}")
        return HttpResponse(status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        user_id = session["metadata"]["user_id"]
        product_id = session["metadata"]["product_id"]

        print(f"Payment success for user {user_id}, product {product_id}")
        TrafficImage.objects.filter(id=product_id).update(status=True, stripe_payment_id=session["payment_intent"])

    return HttpResponse(status=200)
