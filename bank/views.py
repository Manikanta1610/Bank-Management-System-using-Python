from django.shortcuts import render, redirect
from .models import Account
from .utils import encrypt, generate_acc_no
from .decorators import login_required   # 👈 NEW

def home(request):
    acc = None

    if 'acc_no' in request.session:
        acc = Account.objects.get(acc_no=request.session['acc_no'])

    return render(request, 'home.html', {'acc': acc})


def create_account(request):
    if request.method == "POST":
        acc = Account.objects.create(
            acc_no = generate_acc_no(),
            name = request.POST['name'],
            mobile = request.POST['mobile'],
            aadhar = request.POST['aadhar'],
            address = request.POST['address'],
            dob = request.POST['dob'],
            gender = request.POST['gender'],
            occupation = request.POST['occupation']
        )
        return redirect('setpin', acc_no=acc.acc_no)

    return render(request,'create_account.html')


def set_pin(request, acc_no):
    acc = Account.objects.get(acc_no=acc_no)

    if request.method == "POST":
        pin = request.POST['pin']
        acc.pin = encrypt(pin)
        acc.save()
        return redirect('login')

    return render(request,'set_pin.html', {'acc':acc})


def login_view(request):
    if request.method == "POST":
        acc_no = request.POST['acc_no']
        pin = encrypt(request.POST['pin'])

        try:
            acc = Account.objects.get(acc_no=acc_no, pin=pin)
            request.session['acc_no'] = acc.acc_no
            return redirect('dashboard')
        except:
            return render(request,'login.html', {'error':'Invalid details'})

    return render(request,'login.html')


# 🔐 PROTECTED VIEWS BELOW


@login_required
def dashboard(request):
    acc = Account.objects.get(acc_no=request.session['acc_no'])
    return render(request,'dashboard.html', {'acc':acc})


@login_required
def deposit(request):
    acc = Account.objects.get(acc_no=request.session['acc_no'])

    if request.method == "POST":
        amt = float(request.POST['amount'])
        acc.balance += amt
        acc.save()
        return redirect('dashboard')

    return render(request,'deposit.html')


@login_required
def withdraw(request):
    acc = Account.objects.get(acc_no=request.session['acc_no'])
    error = None

    if request.method == "POST":
        amt = float(request.POST['amount'])

        if acc.balance >= amt:
            acc.balance -= amt
            acc.save()
            return redirect('dashboard')
        else:
            error = "Insufficient Funds ❌"

    return render(request, 'withdraw.html', {'error': error})


def logout_view(request):
    request.session.flush()   # clears session
    return redirect('login')

@login_required
def reset_pin(request):
    acc = Account.objects.get(acc_no=request.session['acc_no'])
    error = None
    success = None

    if request.method == "POST":
        old_pin = encrypt(request.POST['old_pin'])
        new_pin = request.POST['new_pin']
        confirm_pin = request.POST['confirm_pin']

        # check old pin
        if acc.pin != old_pin:
            error = "Old PIN is incorrect ❌"

        # check new pin match
        elif new_pin != confirm_pin:
            error = "New PIN and Confirm PIN do not match ❌"

        # check length
        elif len(new_pin) != 6:
            error = "PIN must be 6 digits"

        else:
            acc.pin = encrypt(new_pin)
            acc.save()
            success = "PIN Updated Successfully ✅"

    return render(request, 'reset_pin.html', {
        'error': error,
        'success': success
    })

from .utils import encrypt

@login_required
def transfer(request):
    sender = Account.objects.get(acc_no=request.session['acc_no'])
    error = None
    success = None

    if request.method == "POST":
        receiver_acc_no = request.POST['receiver']
        amount = float(request.POST['amount'])
        pin = encrypt(request.POST['pin'])

        # check PIN first
        if sender.pin != pin:
            error = "Incorrect PIN ❌"
            return render(request, 'transfer.html', {'error': error})

        # check receiver exists
        try:
            receiver = Account.objects.get(acc_no=receiver_acc_no)
        except:
            error = "Receiver account not found ❌"
            return render(request, 'transfer.html', {'error': error})

        # cannot send to self
        if receiver.acc_no == sender.acc_no:
            error = "You cannot transfer to your own account ❌"

        # insufficient balance
        elif sender.balance < amount:
            error = "Insufficient Balance ❌"

        else:
            sender.balance -= amount
            receiver.balance += amount
            sender.save()
            receiver.save()
            success = "Money transferred successfully ✅"

    return render(request, 'transfer.html', {
        'error': error,
        'success': success
    })
