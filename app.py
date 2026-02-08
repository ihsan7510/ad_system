import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_login import LoginManager, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Ad, Settings
from auth import auth as auth_blueprint

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.register_blueprint(auth_blueprint)

    # --- Routes ---

    @app.route('/')
    def index():
        return redirect(url_for('player'))

    @app.route('/player')
    def player():
        settings = Settings.query.first()
        if not settings:
            settings = Settings()
            db.session.add(settings)
            db.session.commit()
        return render_template('player.html', settings=settings)

    @app.route('/dashboard')
    @login_required
    def admin_dashboard():
        ads = Ad.query.order_by(Ad.order).all()
        settings = Settings.query.first()
        return render_template('dashboard.html', ads=ads, settings=settings)

    # --- API Routes for Player ---

    @app.route('/api/ads')
    def get_ads():
        ads = Ad.query.order_by(Ad.order).all()
        settings = Settings.query.first()
        ads_data = []
        for ad in ads:
            # Use global setting for images/ppt, specific duration for video (if we had it, currently video uses file length)
            # But the Ad model has a duration field which was defaults to 10.
            # We want to override it for images/ppt with the global setting.
            duration = ad.duration
            if ad.file_type in ['image', 'ppt']:
                duration = settings.image_duration if settings else 10

            ads_data.append({
                'id': ad.id,
                'url': url_for('static', filename='uploads/' + ad.filename),
                'type': ad.file_type,
                'duration': duration
            })
        return jsonify(ads_data) # <--- Replaces the whole function body

    @app.route('/api/status')
    def get_status():
        settings = Settings.query.first()
        
        # Read motion state from file
        motion_detected = False
        state_file = os.path.join(app.config['BASE_DIR'], 'motion.state')
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    content = f.read().strip()
                    if content == '1':
                        motion_detected = True
            except:
                pass

        return jsonify({
            'motion_enabled': settings.motion_enabled,
            'motion_timeout': settings.motion_timeout,
            'motion_detected': motion_detected,
            'image_duration': settings.image_duration
        })

    # --- Admin API Routes ---

    @app.route('/api/upload', methods=['POST'])
    @login_required
    def upload_ad():
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            file_type = 'image' if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')) else 'ppt' if filename.lower().endswith(('.ppt', '.pptx')) else 'video'
            
            new_ad = Ad(filename=filename, file_type=file_type)
            db.session.add(new_ad)
            db.session.commit()
            
            return jsonify({'success': True})
        
        return jsonify({'error': 'Upload failed'}), 500

    @app.route('/api/delete_ad/<int:ad_id>', methods=['DELETE'])
    @login_required
    def delete_ad(ad_id):
        ad = Ad.query.get_or_404(ad_id)
        # Delete file from disk
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], ad.filename))
        except OSError:
            pass # File might be missing
        
        db.session.delete(ad)
        db.session.commit()
        return jsonify({'success': True})

    @app.route('/api/settings', methods=['POST'])
    @login_required
    def update_settings():
        settings = Settings.query.first()
        data = request.json
        
        if 'motion_enabled' in data:
            settings.motion_enabled = data['motion_enabled']
        if 'motion_timeout' in data:
            settings.motion_timeout = int(data['motion_timeout'])
        if 'primary_color' in data:
            settings.primary_color = data['primary_color']
        if 'image_duration' in data:
            settings.image_duration = int(data['image_duration'])
        
        db.session.commit()
        return jsonify({'success': True})

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
        # Create default admin if not exists
        if not User.query.filter_by(username='admin').first():
            from werkzeug.security import generate_password_hash
            user = User(username='admin', password_hash=generate_password_hash('admin'))
            db.session.add(user)
            
            # Create default settings
            if not Settings.query.first():
                db.session.add(Settings())
                
            db.session.commit()
            print("Default admin user created.")
            
    app.run(host='0.0.0.0', port=5000, debug=True)
