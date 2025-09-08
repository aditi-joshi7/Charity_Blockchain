from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from models import db, User, Donation, Campaign
from datetime import datetime
import os
from werkzeug.exceptions import HTTPException
from blockchain import BlockchainManager

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///charity.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_ENABLED'] = True

# Initialize extensions
db.init_app(app)
csrf = CSRFProtect(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize blockchain manager
blockchain = BlockchainManager()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Error handlers
@app.errorhandler(HTTPException)
def handle_exception(e):
    return render_template('error.html', error=e), e.code

@app.errorhandler(Exception)
def handle_generic_error(e):
    db.session.rollback()
    return render_template('error.html', error="An unexpected error occurred."), 500

# Create database tables
with app.app_context():
    db.create_all()

# Home Page
@app.route('/')
def home():
    try:
        active_campaigns = Campaign.query.filter_by(active=True).all()
        # Get blockchain campaign details
        blockchain_campaigns = {}
        for campaign in active_campaigns:
            blockchain_details = blockchain.get_campaign_details(str(campaign.id))
            if blockchain_details:
                blockchain_campaigns[campaign.id] = blockchain_details
        return render_template('home.html', campaigns=active_campaigns, blockchain_campaigns=blockchain_campaigns)
    except Exception as e:
        flash('Error loading campaigns. Please try again later.', 'error')
        return render_template('home.html', campaigns=[])

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            user = User.query.filter_by(username=request.form['username']).first()
            if user and user.check_password(request.form['password']):
                login_user(user)
                flash('Logged in successfully!', 'success')
                return redirect(url_for('home'))
            flash('Invalid username or password', 'error')
        except Exception as e:
            flash('An error occurred during login. Please try again.', 'error')
    return render_template('login.html')

# Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            if User.query.filter_by(username=request.form['username']).first():
                flash('Username already exists', 'error')
                return redirect(url_for('register'))
            
            if request.form['password'] != request.form['confirm_password']:
                flash('Passwords do not match', 'error')
                return redirect(url_for('register'))
            
            user = User(
                username=request.form['username'],
                email=request.form['email']
            )
            user.set_password(request.form['password'])
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'error')
    return render_template('register.html')

# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('home'))

# Specific Category Pages
@app.route('/food')
def food():
    try:
        campaigns = Campaign.query.filter_by(category='food', active=True).all()
        blockchain_campaigns = {}
        for campaign in campaigns:
            blockchain_details = blockchain.get_campaign_details(str(campaign.id))
            if blockchain_details:
                blockchain_campaigns[campaign.id] = blockchain_details
        return render_template('food.html', campaigns=campaigns, blockchain_campaigns=blockchain_campaigns)
    except Exception as e:
        flash('Error loading food campaigns. Please try again later.', 'error')
        return render_template('food.html', campaigns=[])

@app.route('/health')
def health():
    try:
        campaigns = Campaign.query.filter_by(category='health', active=True).all()
        blockchain_campaigns = {}
        for campaign in campaigns:
            blockchain_details = blockchain.get_campaign_details(str(campaign.id))
            if blockchain_details:
                blockchain_campaigns[campaign.id] = blockchain_details
        return render_template('health.html', campaigns=campaigns, blockchain_campaigns=blockchain_campaigns)
    except Exception as e:
        flash('Error loading health campaigns. Please try again later.', 'error')
        return render_template('health.html', campaigns=[])

@app.route('/education')
def education():
    try:
        campaigns = Campaign.query.filter_by(category='education', active=True).all()
        blockchain_campaigns = {}
        for campaign in campaigns:
            blockchain_details = blockchain.get_campaign_details(str(campaign.id))
            if blockchain_details:
                blockchain_campaigns[campaign.id] = blockchain_details
        return render_template('education.html', campaigns=campaigns, blockchain_campaigns=blockchain_campaigns)
    except Exception as e:
        flash('Error loading education campaigns. Please try again later.', 'error')
        return render_template('education.html', campaigns=[])

@app.route('/disaster')
def disaster():
    try:
        campaigns = Campaign.query.filter_by(category='disaster', active=True).all()
        blockchain_campaigns = {}
        for campaign in campaigns:
            blockchain_details = blockchain.get_campaign_details(str(campaign.id))
            if blockchain_details:
                blockchain_campaigns[campaign.id] = blockchain_details
        return render_template('disaster.html', campaigns=campaigns, blockchain_campaigns=blockchain_campaigns)
    except Exception as e:
        flash('Error loading disaster campaigns. Please try again later.', 'error')
        return render_template('disaster.html', campaigns=[])

# Donation Page
@app.route('/donate', methods=['GET', 'POST'])
@login_required
def donate():
    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            if amount <= 0:
                flash('Invalid donation amount', 'error')
                return redirect(url_for('donate'))
            
            # Create donation in database
            donation = Donation(
                amount=amount,
                category=request.form['category'],
                user_id=current_user.id,
                anonymous=bool(request.form.get('anonymous'))
            )
            db.session.add(donation)
            
            # Update campaign amount if campaign_id is provided
            campaign_id = request.form.get('campaign_id')
            if campaign_id:
                campaign = Campaign.query.get(campaign_id)
                if campaign:
                    campaign.current_amount += amount
                    if campaign.current_amount >= campaign.target_amount:
                        campaign.active = False
            
            # Record donation on blockchain
            blockchain_success = blockchain.make_donation(
                request.form['category'],
                campaign_id if campaign_id else 'general',
                amount,
                bool(request.form.get('anonymous'))
            )
            
            if not blockchain_success:
                flash('Warning: Donation recorded in database but failed to record on blockchain.', 'warning')
            
            db.session.commit()
            flash('Thank you for your donation!', 'success')
            return redirect(url_for('home'))
        except ValueError:
            flash('Invalid donation amount', 'error')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during donation. Please try again.', 'error')
    
    try:
        campaigns = Campaign.query.filter_by(active=True).all()
        return render_template('donate.html', campaigns=campaigns)
    except Exception as e:
        flash('Error loading campaigns. Please try again later.', 'error')
        return render_template('donate.html', campaigns=[])

# User Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    try:
        user_donations = Donation.query.filter_by(user_id=current_user.id).all()
        blockchain_donations = {}
        for donation in user_donations:
            blockchain_details = blockchain.get_donation_details(donation.id)
            if blockchain_details:
                blockchain_donations[donation.id] = blockchain_details
        return render_template('dashboard.html', donations=user_donations, blockchain_donations=blockchain_donations)
    except Exception as e:
        flash('Error loading dashboard. Please try again later.', 'error')
        return render_template('dashboard.html', donations=[])

if __name__ == '__main__':
    app.run(debug=True)