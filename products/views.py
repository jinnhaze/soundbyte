from django.contrib import messages
from django.shortcuts import render, get_object_or_404,redirect
from .models import Headphone,ProductImage,CartItem,Order,OrderItem
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm  
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required


def home(request):
    # Get the search query 'q' from the URL
    query = request.GET.get('q')
    
    if query:
        # Filter products where the name contains the search text
        headphones = Headphone.objects.filter(name__icontains=query)
    else:
        # If no search, show everything
        headphones = Headphone.objects.all()
        
    return render(request, 'home.html', {'headphones': headphones})

def product_detail(request, pk):
    # Now Django knows where to find 'Product'
    product = get_object_or_404(Headphone, pk=pk)
    return render(request, 'detail.html', {'product': product})

def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


from django.shortcuts import render, get_object_or_404, redirect
from .models import Headphone, CartItem

@login_required(login_url='login')
def add_to_cart(request, pk):
    product = get_object_or_404(Headphone, pk=pk)
    qty = int(request.POST.get('quantity', 1))
    
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    
    if not created:
        cart_item.quantity += qty
    else:
        cart_item.quantity = qty
        
    cart_item.save()
    
    # ADD THE SUCCESS MESSAGE
    messages.success(request, f'Succesfully added {product.name} to your bag!')
    
    # REDIRECT BACK TO DETAIL PAGE (instead of cart_summary)
    return redirect('product_detail', pk=pk)

@login_required(login_url='login')
def cart_summary(request):
    items = CartItem.objects.filter(user=request.user)
    
    # Pre-calculates subtotal for each item row
    for item in items:
        item.subtotal = item.product.price * item.quantity 
        
    total = sum(item.subtotal for item in items)
    
    return render(request, 'cart.html', {
        'cart_items': items,  # This name MUST match the HTML loop
        'total': total
    })

def update_cart_quantity(request, pk, action):
    cart_item = get_object_or_404(CartItem, pk=pk, user=request.user)
    
    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete() # Remove item if quantity goes to 0
            
    return redirect('cart_summary')

def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, user=request.user)
    cart_item.delete()
    return redirect('cart_summary')

def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    # 1. STOP: Check if the cart is empty before doing anything else
    if not cart_items.exists():
        messages.info(request, "Add some gear to your bag before checking out!")
        return redirect('cart_summary')

    total = sum(item.product.price * item.quantity for item in cart_items)

    if request.method == 'POST':
        # 2. CREATE: Proceed with order creation if the cart has items
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            zip_code=request.POST.get('zip_code'),
            total_amount=total
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        cart_items.delete() 
        messages.success(request, "Order placed successfully!")
        return redirect('home')

    return render(request, 'checkout.html', {'total': total})




@login_required
def order_history(request):
    # Fetch all orders for the current user, newest first
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order.html', {'orders': orders})


@login_required(login_url='login')
def account_details(request):
    # Fetch data for the template
    cart_count = CartItem.objects.filter(user=request.user).count()
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'account.html', {
        'user': request.user,
        'cart_count': cart_count,
        'recent_orders': orders
    })