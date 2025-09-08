import secrets,os, requests, random , json# type: ignore
from functools import wraps
from flask import render_template,request,flash,redirect,url_for,session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Message # type: ignore

from pkg import app, mail
from pkg.models import db, Product,Users, Carts,Checkout,OrderDetails, Payment, Orders
from pkg.forms import UserSignUpForm, UserLoginForm, SettingsForm # type: ignore


def login_required(f):
    @wraps(f)
    def login_decorator(*args, **kwargs):
        if session.get('isonline') != None:
            return f(*args,**kwargs)
        else:
            flash('You need to be logged in', category='error')
            return redirect(url_for('home'))
    return login_decorator

@app.route('/')
def home():
    products = Product.query.all()
    return render_template('users/home.html',products=products)

@app.route('/user/signup/',methods=['POST','GET'])
def signup():
    form=UserSignUpForm()

    if request.method == 'POST' and form.validate_on_submit():
        print(form.validate_on_submit())
        print(form.data)

        try:
            fname = form.fname.data
            lname = form.lname.data
            uname = form.username.data
            email = form.email.data
            phone = form.phone.data
            pwd = form.password.data
            pwd2 = form.cpassword.data

            if pwd != pwd2:
                raise ValueError('Both password must match!')
            
            existing_user = Users.query.filter_by(email=email).first()

            if existing_user:
                raise ValueError('User with this email already exists')

            if pwd:
                hashed_pwd = generate_password_hash(pwd)
            
            users = Users(fname=fname, lname=lname, username=uname, email=email, phone=phone,pwd=hashed_pwd)

            db.session.add(users)
            db.session.commit()

            flash('Signup was successful','success')
            return redirect(url_for('login'))

        except ValueError as ve:
            flash(str(ve), 'danger')
        except Exception as e:
            flash(str(e),'danger')
            app.logger.error("An error occurred: %s", e, exc_info=True)


    return render_template('users/signup.html', form=form)

@app.route('/user/login/', methods=['GET','POST'])
def login():
    form=UserLoginForm()

    if request.method == 'POST' and form.validate_on_submit():
        try:
            username = form.username.data
            pwd = form.password.data


            user = Users.query.filter((Users.username==username)|(Users.email==username)|(Users.phone==username)).first()

            if not user:
                raise ValueError('Invalid username, signup if you don\'t have an account')
            else:
                hash = check_password_hash(user.pwd, pwd)
                if user and hash:
                    session['isonline'] = user.user_id
                    flash('Login successful','success')
                    return redirect(url_for('home'))
                else:
                    raise ValueError('Invalid password!')
        except ValueError as ve:
            flash(str(ve),'danger')
            return redirect(url_for('login'))

    return render_template('users/login.html',form=form)

@app.route('/cart/add/<int:id>/')
@login_required
def cart_add(id):
    user_id = session.get('isonline')

    try:
        in_cart = Carts.query.filter_by(cart_prod_id=id).first()

        if in_cart:
            raise ValueError('Item already in cart!')
        else:
            cart = Carts(cart_prod_id=id,cart_user_id=user_id)
            db.session.add(cart)
            db.session.commit()

            flash('Product added to cart!', 'success')
        return redirect(url_for('home'))
        
    except ValueError as ve:
        flash(str(ve),'danger')
        return redirect(url_for('home'))
    except Exception as e:
        flash(str(e),'danger')

@app.route('/user/cart/')
@login_required
def mycart():
    user_id = session.get('isonline')
    items = Carts.query.filter_by(cart_user_id=user_id).all()

    for item in items:
        id = item.cart_id

    return render_template('users/cart.html',items=items,id=id)


@app.route('/remove/item/<int:id>/')
@login_required
def remove_item(id):
   
    product = Carts.query.get(id)
    # product = Product.query.filter_by(product_id=id)
    db.session.delete(product)
    db.session.commit()

    flash('Product removed successfully','success')
    return redirect(url_for("mycart"))

@app.route('/checkout/<int:id>', methods=["GET",'POST'])
@login_required
def checkout(id):
    id = session.get('isonline')
    check = db.session.query(Checkout).filter_by(cart_id=id)

    if request.method == 'POST':
        cart_id = request.form.get('cart_id')
        prod_id = request.form.get('prod_id')
        user_id = id
        price = request.form.get('price')
        qty = request.form.get('quantity')

        in_checkout = Checkout.query.filter_by(cart_id=cart_id).first()

        if in_checkout:
            db.session.delete(in_checkout)
            db.session.commit
        
        checkout = Checkout(cart_id=cart_id,prod_id=prod_id,user_id=user_id,price=price,quantity=qty)

        db.session.add(checkout)
        db.session.commit()

        flash('Your checkout is ready for payment','success')
        return redirect(url_for('checkout',id=cart_id))
    return render_template('users/checkout.html',check=check)