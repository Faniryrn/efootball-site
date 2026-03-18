from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cle_secrete_tres_longue_pour_securite_123456'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///efootball.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'

# MODÈLES DE BASE DE DONNÉES
class Admin(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Membre(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pseudo = db.Column(db.String(80), unique=True, nullable=False)
    nom_complet = db.Column(db.String(100))
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(20))
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.Column(db.String(50), default='Membre')
    points = db.Column(db.Integer, default=0)

class InscriptionTournoi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pseudo = db.Column(db.String(80), nullable=False)
    tournoi_semaine = db.Column(db.String(20))
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='En attente')

class DemandeTeam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pseudo = db.Column(db.String(80), nullable=False)
    niveau = db.Column(db.String(50))
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(20))
    date_demande = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='En attente')

class VenteCompte(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200))
    prix = db.Column(db.Float)
    disponibilite = db.Column(db.Boolean, default=True)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)

class Entrainement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    heure = db.Column(db.String(10))
    type = db.Column(db.String(50))
    participants = db.Column(db.String(500))

class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipe1 = db.Column(db.String(100))
    equipe2 = db.Column(db.String(100))
    score1 = db.Column(db.Integer)
    score2 = db.Column(db.Integer)
    date_match = db.Column(db.String(20))
    competition = db.Column(db.String(100))

class Reglement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200))
    contenu = db.Column(db.Text)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

# ROUTES PUBLIQUES
@app.route('/')
def accueil():
    return render_template('accueil.html')

@app.route('/tournoi', methods=['GET', 'POST'])
def tournoi():
    if request.method == 'POST':
        inscription = InscriptionTournoi(
            pseudo=request.form['pseudo'],
            tournoi_semaine=request.form['semaine']
        )
        db.session.add(inscription)
        db.session.commit()
        flash('Inscription au tournoi enregistrée!', 'success')
        return redirect(url_for('tournoi'))
    
    inscriptions = InscriptionTournoi.query.all()
    return render_template('tournoi.html', inscriptions=inscriptions)

@app.route('/vente-comptes')
def vente_comptes():
    comptes = VenteCompte.query.filter_by(disponibilite=True).all()
    return render_template('vente_comptes.html', comptes=comptes)

@app.route('/rejoindre-team', methods=['GET', 'POST'])
def rejoindre_team():
    if request.method == 'POST':
        demande = DemandeTeam(
            pseudo=request.form['pseudo'],
            niveau=request.form['niveau'],
            email=request.form['email'],
            telephone=request.form['telephone']
        )
        db.session.add(demande)
        db.session.commit()
        flash('Demande envoyée avec succès!', 'success')
        return redirect(url_for('rejoindre_team'))
    return render_template('rejoindre_team.html')

@app.route('/membres')
def membres():
    membres_liste = Membre.query.all()
    return render_template('membres.html', membres=membres_liste)

@app.route('/entrainements')
def entrainements():
    entrainements_liste = Entrainement.query.all()
    return render_template('entrainements.html', entrainements=entrainements_liste)

@app.route('/classement')
def classement():
    classement_liste = Membre.query.order_by(Membre.points.desc()).all()
    return render_template('classement.html', classement=classement_liste)

@app.route('/resultats')
def resultats():
    matches = Match.query.all()
    return render_template('resultats.html', matches=matches)

@app.route('/reglement')
def reglement():
    regles = Reglement.query.all()
    return render_template('reglement.html', regles=regles)

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/paiement')
def paiement():
    return render_template('paiement.html')

# ROUTES ADMIN
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        admin = Admin.query.filter_by(username=username).first()
        
        if admin and admin.check_password(password):
            login_user(admin)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Identifiants incorrects', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('accueil'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    return render_template('admin/dashboard.html')

@app.route('/admin/tournoi/manage', methods=['GET', 'POST'])
@login_required
def manage_tournoi():
    if request.method == 'POST':
        # Mise à jour du statut
        inscription_id = request.form.get('inscription_id')
        nouveau_statut = request.form.get('statut')
        inscription = InscriptionTournoi.query.get(inscription_id)
        if inscription:
            inscription.statut = nouveau_statut
            db.session.commit()
            flash('Statut mis à jour!', 'success')
    
    inscriptions = InscriptionTournoi.query.all()
    return render_template('admin/tournoi.html', inscriptions=inscriptions)

@app.route('/admin/membres/manage', methods=['GET', 'POST'])
@login_required
def manage_membres():
    if request.method == 'POST':
        if 'ajouter' in request.form:
            membre = Membre(
                pseudo=request.form['pseudo'],
                nom_complet=request.form['nom'],
                email=request.form['email'],
                telephone=request.form['telephone']
            )
            db.session.add(membre)
            db.session.commit()
            flash('Membre ajouté!', 'success')
        elif 'supprimer' in request.form:
            membre = Membre.query.get(request.form['membre_id'])
            db.session.delete(membre)
            db.session.commit()
            flash('Membre supprimé!', 'success')
    
    membres_liste = Membre.query.all()
    return render_template('admin/membres.html', membres=membres_liste)

@app.route('/admin/demandes')
@login_required
def voir_demandes():
    demandes = DemandeTeam.query.all()
    return render_template('admin/demandes.html', demandes=demandes)

@app.route('/admin/demande/accepter/<int:id>')
@login_required
def accepter_demande(id):
    demande = DemandeTeam.query.get(id)
    if demande:
        demande.statut = 'Accepté'
        # Créer automatiquement un membre
        membre = Membre(
            pseudo=demande.pseudo,
            email=demande.email,
            telephone=demande.telephone
        )
        db.session.add(membre)
        db.session.commit()
        flash('Demande acceptée et membre créé!', 'success')
    return redirect(url_for('voir_demandes'))

@app.route('/admin/ventes/manage', methods=['GET', 'POST'])
@login_required
def manage_ventes():
    if request.method == 'POST':
        if 'ajouter' in request.form:
            compte = VenteCompte(
                description=request.form['description'],
                prix=float(request.form['prix'])
            )
            db.session.add(compte)
            db.session.commit()
            flash('Compte ajouté!', 'success')
        elif 'supprimer' in request.form:
            compte = VenteCompte.query.get(request.form['compte_id'])
            db.session.delete(compte)
            db.session.commit()
            flash('Compte supprimé!', 'success')
    
    comptes = VenteCompte.query.all()
    return render_template('admin/ventes.html', comptes=comptes)

@app.route('/admin/reglement/manage', methods=['GET', 'POST'])
@login_required
def manage_reglement():
    if request.method == 'POST':
        if 'ajouter' in request.form:
            regle = Reglement(
                titre=request.form['titre'],
                contenu=request.form['contenu']
            )
            db.session.add(regle)
            db.session.commit()
            flash('Règle ajoutée!', 'success')
    
    regles = Reglement.query.all()
    return render_template('admin/reglement.html', regles=regles)

# INITIALISATION
def init_db():
    db.create_all()
    # Créer admin par défaut
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        admin = Admin(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin créé: admin / admin123")

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
