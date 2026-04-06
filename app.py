import os
import json
import random
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify
from flask_mysqldb import MySQL
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'healthmonitor_secret_2025'

# MySQL Configuration 
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'bhanu534'          # change to your MySQL password
app.config['MYSQL_DB'] = 'healthmonitor'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

# Jinja2 context processors 
@app.context_processor
def inject_globals():
    return {'now': datetime.now()}


#  Upload Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER_REPORTS = os.path.join(BASE_DIR, 'uploads', 'reports')
UPLOAD_FOLDER_CAMERA  = os.path.join(BASE_DIR, 'uploads', 'camera')
ALLOWED_REPORT_EXT    = {'pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx'}
ALLOWED_CAMERA_EXT    = {'jpg', 'jpeg', 'png', 'mp4', 'webm', 'mov'}
MAX_CONTENT_LENGTH    = 50 * 1024 * 1024   # 50 MB

app.config['UPLOAD_FOLDER_REPORTS'] = UPLOAD_FOLDER_REPORTS
app.config['UPLOAD_FOLDER_CAMERA']  = UPLOAD_FOLDER_CAMERA
app.config['MAX_CONTENT_LENGTH']    = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER_REPORTS, exist_ok=True)
os.makedirs(UPLOAD_FOLDER_CAMERA,  exist_ok=True)


#  Helpers 
def allowed_file(filename, allowed_set):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set


def get_db_cursor():
    return mysql.connection.cursor()


def get_unread_alert_count():
    try:
        cur = get_db_cursor()
        cur.execute("SELECT COUNT(*) AS cnt FROM health_alerts WHERE user_id=1 AND is_read=FALSE")
        row = cur.fetchone()
        cur.close()
        return row['cnt'] if row else 0
    except Exception:
        return 3


def ai_health_summary(members):
    """Simulated AI logic to generate health summary."""
    critical = sum(1 for m in members if m['health_status'] == 'Critical')
    fair      = sum(1 for m in members if m['health_status'] == 'Fair')
    good      = sum(1 for m in members if m['health_status'] in ('Good', 'Excellent'))
    total     = len(members)

    if critical > 0:
        overall = 'Needs Attention'
        color   = 'danger'
    elif fair > 0:
        overall = 'Moderate'
        color   = 'warning'
    else:
        overall = 'All Good'
        color   = 'success'

    score = round(((good * 100) + (fair * 60) + (critical * 20)) / max(total, 1))
    return {'overall': overall, 'color': color, 'score': score,
            'critical': critical, 'fair': fair, 'good': good, 'total': total}


def generate_ai_insights(members):
    """Simulated AI insights engine."""
    insights = []
    trends   = []
    recs     = []

    for m in members:
        # Blood pressure ke diiye 
        bp = m.get('blood_pressure', '120/80')
        try:
            sys_bp, dia_bp = map(int, bp.split('/'))
            if sys_bp > 135 or dia_bp > 85:
                insights.append({
                    'icon': 'fa-heart-pulse', 'color': 'danger',
                    'member': m['name'],
                    'title': 'Elevated Blood Pressure',
                    'detail': f"BP reading {bp} mmHg is above optimal range. Consistent monitoring advised.",
                    'severity': 'High'
                })
                recs.append(f"Reduce sodium intake and increase aerobic activity for {m['name']}.")
        except Exception:
            pass

        # SpO2 analysis 
        spo2 = m.get('spo2', 98)
        if spo2 < 97:
            insights.append({
                'icon': 'fa-lungs', 'color': 'warning',
                'member': m['name'],
                'title': 'SpO₂ Below Optimal',
                'detail': f"Oxygen saturation at {spo2}%. Values below 97% warrant attention.",
                'severity': 'Medium'
            })

        # Heart rate 
        hr = m.get('heart_rate', 72)
        if hr > 90:
            insights.append({
                'icon': 'fa-wave-square', 'color': 'warning',
                'member': m['name'],
                'title': 'Elevated Resting Heart Rate',
                'detail': f"Resting HR of {hr} bpm is above the 60–90 bpm normal range.",
                'severity': 'Medium'
            })
        elif hr < 55:
            insights.append({
                'icon': 'fa-wave-square', 'color': 'info',
                'member': m['name'],
                'title': 'Low Resting Heart Rate',
                'detail': f"Resting HR of {hr} bpm may indicate athletic fitness or bradycardia.",
                'severity': 'Low'
            })

        # Conditions
        if m.get('conditions'):
            for cond in m['conditions'].split(','):
                cond = cond.strip()
                if 'Diabetes' in cond:
                    recs.append(f"Monitor blood glucose twice daily for {m['name']}. Avoid refined sugars.")
                if 'Hypertension' in cond:
                    recs.append(f"Maintain DASH diet and 30 min daily walks for {m['name']}.")
                if 'Asthma' in cond:
                    recs.append(f"Keep rescue inhaler accessible for {m['name']}. Avoid allergens.")

    # Trends (simulated weekly data)
    trends = [
        {'label': 'Avg Heart Rate', 'value': '76 bpm', 'change': '-2%', 'direction': 'down', 'good': True},
        {'label': 'Avg Blood Pressure', 'value': '125/82', 'change': '+1%', 'direction': 'up', 'good': False},
        {'label': 'Avg SpO₂', 'value': '97.6%', 'change': '0%', 'direction': 'stable', 'good': True},
        {'label': 'Steps (Family Avg)', 'value': '6,240', 'change': '+12%', 'direction': 'up', 'good': True},
        {'label': 'Sleep Quality', 'value': '72%', 'change': '+5%', 'direction': 'up', 'good': True},
        {'label': 'Stress Index', 'value': 'Moderate', 'change': '-8%', 'direction': 'down', 'good': True},
    ]

    if not recs:
        recs = [
            "Maintain current exercise routine — family health metrics are stable.",
            "Schedule annual dental check-ups for all family members.",
            "Ensure adequate hydration (2–3 litres/day) especially in summer months.",
            "Consider a family health screening package this quarter.",
        ]

    return {'insights': insights, 'trends': trends, 'recommendations': recs}


def humanize_bytes(size):
    if size < 1024:
        return f"{size} B"
    elif size < 1024 ** 2:
        return f"{size/1024:.1f} KB"
    else:
        return f"{size/1024**2:.1f} MB"


#  Routes

@app.route('/')
def dashboard():
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM family_members WHERE user_id=1")
        members = cur.fetchall()
        cur.execute("SELECT * FROM health_alerts WHERE user_id=1 ORDER BY created_at DESC LIMIT 5")
        alerts = cur.fetchall()
        cur.execute("SELECT * FROM reports WHERE user_id=1 ORDER BY uploaded_at DESC LIMIT 3")
        recent_reports = cur.fetchall()
        cur.execute("SELECT * FROM users WHERE id=1")
        user = cur.fetchone()
        cur.close()
    except Exception as e:
        members, alerts, recent_reports = [], [], []
        user = {'name': 'Bhanu Chaudhary', 'email': 'bhanuhaudhary534@gmail.com'}
        flash(f"Database connection issue: {e}", "warning")

    summary     = ai_health_summary(members)
    alert_count = get_unread_alert_count()

    # Simulated daily vitals for the logged-in user
    daily_vitals = {
        'heart_rate': 74, 'blood_pressure': '118/78',
        'spo2': 98, 'temperature': 98.4, 'steps': 7240
    }

    # Weekly chart data 
    chart_labels = [(datetime.today() - timedelta(days=i)).strftime('%d %b') for i in range(6, -1, -1)]
    hr_data  = [random.randint(70, 82) for _ in range(7)]
    bp_data  = [random.randint(115, 128) for _ in range(7)]
    spo2_data = [random.randint(96, 99) for _ in range(7)]

    return render_template('dashboard.html',
                           user=user, members=members, alerts=alerts,
                           recent_reports=recent_reports, summary=summary,
                           daily_vitals=daily_vitals, alert_count=alert_count,
                           chart_labels=json.dumps(chart_labels),
                           hr_data=json.dumps(hr_data),
                           bp_data=json.dumps(bp_data),
                           spo2_data=json.dumps(spo2_data))


@app.route('/family')
def family():
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM family_members WHERE user_id=1 ORDER BY id")
        members = cur.fetchall()
        cur.close()
    except Exception as e:
        members = []
        flash(f"Database error: {e}", "warning")

    alert_count = get_unread_alert_count()
    return render_template('family.html', members=members, alert_count=alert_count)


@app.route('/family/add', methods=['GET', 'POST'])
def family_add():
    alert_count = get_unread_alert_count()
    if request.method == 'POST':
        data = request.form
        try:
            cur = get_db_cursor()
            cur.execute("""
                INSERT INTO family_members
                    (user_id, name, relationship, dob, blood_group, height_cm,
                     weight_kg, heart_rate, blood_pressure, spo2, temperature,
                     health_status, last_checkup, conditions)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (1, data['name'], data['relationship'],
                  data.get('dob') or None, data.get('blood_group'),
                  data.get('height_cm') or None, data.get('weight_kg') or None,
                  data.get('heart_rate') or 72, data.get('blood_pressure') or '120/80',
                  data.get('spo2') or 98, data.get('temperature') or 98.6,
                  data.get('health_status', 'Good'),
                  data.get('last_checkup') or None, data.get('conditions')))
            mysql.connection.commit()
            cur.close()
            flash(f"{data['name']} added to your family profile.", "success")
        except Exception as e:
            flash(f"Error adding member: {e}", "danger")
        return redirect(url_for('family'))
    return render_template('family_form.html', member=None, alert_count=alert_count)


@app.route('/family/edit/<int:mid>', methods=['GET', 'POST'])
def family_edit(mid):
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        if request.method == 'POST':
            data = request.form
            cur.execute("""
                UPDATE family_members SET
                    name=%s, relationship=%s, dob=%s, blood_group=%s,
                    height_cm=%s, weight_kg=%s, heart_rate=%s,
                    blood_pressure=%s, spo2=%s, temperature=%s,
                    health_status=%s, last_checkup=%s, conditions=%s
                WHERE id=%s AND user_id=1
            """, (data['name'], data['relationship'],
                  data.get('dob') or None, data.get('blood_group'),
                  data.get('height_cm') or None, data.get('weight_kg') or None,
                  data.get('heart_rate') or 72, data.get('blood_pressure') or '120/80',
                  data.get('spo2') or 98, data.get('temperature') or 98.6,
                  data.get('health_status', 'Good'),
                  data.get('last_checkup') or None, data.get('conditions'), mid))
            mysql.connection.commit()
            cur.close()
            flash("Family member updated successfully.", "success")
            return redirect(url_for('family'))

        cur.execute("SELECT * FROM family_members WHERE id=%s AND user_id=1", (mid,))
        member = cur.fetchone()
        cur.close()
        if not member:
            flash("Member not found.", "warning")
            return redirect(url_for('family'))
    except Exception as e:
        flash(f"Error: {e}", "danger")
        return redirect(url_for('family'))

    return render_template('family_form.html', member=member, alert_count=alert_count)


@app.route('/family/delete/<int:mid>', methods=['POST'])
def family_delete(mid):
    try:
        cur = get_db_cursor()
        cur.execute("DELETE FROM family_members WHERE id=%s AND user_id=1", (mid,))
        mysql.connection.commit()
        cur.close()
        flash("Family member removed.", "info")
    except Exception as e:
        flash(f"Error deleting member: {e}", "danger")
    return redirect(url_for('family'))


@app.route('/family/details/<int:mid>')
def family_details(mid):
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM family_members WHERE id=%s AND user_id=1", (mid,))
        member = cur.fetchone()
        cur.execute("SELECT * FROM health_logs WHERE family_member_id=%s ORDER BY logged_at DESC LIMIT 10", (mid,))
        logs = cur.fetchall()
        cur.execute("SELECT * FROM reports WHERE family_member_id=%s ORDER BY uploaded_at DESC", (mid,))
        reports = cur.fetchall()
        cur.close()
        if not member:
            flash("Member not found.", "warning")
            return redirect(url_for('family'))
    except Exception as e:
        flash(f"Error: {e}", "danger")
        return redirect(url_for('family'))

    # Simulated chart data for member
    log_labels = [(datetime.today() - timedelta(days=i*3)).strftime('%d %b') for i in range(6, -1, -1)]
    hr_hist  = [member['heart_rate'] + random.randint(-5, 5) for _ in range(7)]
    bp_hist  = [int(member['blood_pressure'].split('/')[0]) + random.randint(-4, 4) for _ in range(7)]

    return render_template('family_details.html', member=member, logs=logs,
                           reports=reports, alert_count=alert_count,
                           log_labels=json.dumps(log_labels),
                           hr_hist=json.dumps(hr_hist),
                           bp_hist=json.dumps(bp_hist))


@app.route('/camera')
def camera():
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM camera_captures WHERE user_id=1 ORDER BY captured_at DESC LIMIT 12")
        captures = cur.fetchall()
        cur.close()
    except Exception:
        captures = []
    return render_template('camera.html', captures=captures, alert_count=alert_count)


@app.route('/camera/upload', methods=['POST'])
def camera_upload():
    if 'file' not in request.files:
        flash("No file selected.", "warning")
        return redirect(url_for('camera'))

    f = request.files['file']
    if f.filename == '':
        flash("No file selected.", "warning")
        return redirect(url_for('camera'))

    if not allowed_file(f.filename, ALLOWED_CAMERA_EXT):
        flash("File type not allowed. Supported: jpg, png, mp4, webm, mov", "danger")
        return redirect(url_for('camera'))

    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    fname = secure_filename(f"{ts}_{f.filename}")
    fpath = os.path.join(UPLOAD_FOLDER_CAMERA, fname)
    f.save(fpath)

    ext  = fname.rsplit('.', 1)[1].lower()
    ftype = 'video' if ext in ('mp4', 'webm', 'mov') else 'image'
    analyses = [
        "No visible anomalies detected. Skin tone appears normal.",
        "Slight redness detected around nasal area — possible mild inflammation.",
        "Facial symmetry normal. Eye clarity good. No jaundice indicators.",
        "Image quality sufficient for preliminary analysis. Consult physician for clinical assessment.",
    ]
    analysis = random.choice(analyses)

    try:
        cur = get_db_cursor()
        cur.execute("""INSERT INTO camera_captures (user_id, filename, capture_type, analysis_result)
                       VALUES (%s,%s,%s,%s)""", (1, fname, ftype, analysis))
        mysql.connection.commit()
        cur.close()
        flash(f"{'Video' if ftype=='video' else 'Image'} uploaded successfully.", "success")
    except Exception as e:
        flash(f"Upload error: {e}", "danger")

    return redirect(url_for('camera'))


@app.route('/camera/delete/<int:cid>', methods=['POST'])
def camera_delete(cid):
    try:
        cur = get_db_cursor()
        cur.execute("SELECT filename FROM camera_captures WHERE id=%s AND user_id=1", (cid,))
        row = cur.fetchone()
        if row:
            fpath = os.path.join(UPLOAD_FOLDER_CAMERA, row['filename'])
            if os.path.exists(fpath):
                os.remove(fpath)
            cur.execute("DELETE FROM camera_captures WHERE id=%s", (cid,))
            mysql.connection.commit()
            flash("Capture deleted.", "info")
        cur.close()
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for('camera'))


@app.route('/reports')
def reports():
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        cur.execute("""SELECT r.*, fm.name AS member_name
                       FROM reports r
                       LEFT JOIN family_members fm ON r.family_member_id = fm.id
                       WHERE r.user_id=1
                       ORDER BY r.uploaded_at DESC""")
        rpts = cur.fetchall()
        cur.execute("SELECT id, name FROM family_members WHERE user_id=1")
        family = cur.fetchall()
        cur.close()
    except Exception as e:
        rpts, family = [], []
        flash(f"Database error: {e}", "warning")

    for r in rpts:
        r['file_size_human'] = humanize_bytes(r.get('file_size') or 0)

    return render_template('reports.html', reports=rpts, family=family, alert_count=alert_count)


@app.route('/reports/upload', methods=['POST'])
def reports_upload():
    if 'report_file' not in request.files:
        flash("No file part in request.", "warning")
        return redirect(url_for('reports'))

    f = request.files['report_file']
    if f.filename == '':
        flash("No file selected.", "warning")
        return redirect(url_for('reports'))

    if not allowed_file(f.filename, ALLOWED_REPORT_EXT):
        flash("File type not allowed. Supported: pdf, jpg, png, doc, docx", "danger")
        return redirect(url_for('reports'))

    ts     = datetime.now().strftime('%Y%m%d_%H%M%S')
    fname  = secure_filename(f"{ts}_{f.filename}")
    fpath  = os.path.join(UPLOAD_FOLDER_REPORTS, fname)
    f.save(fpath)
    fsize  = os.path.getsize(fpath)

    patient_name = request.form.get('patient_name', 'Unknown')
    member_id    = request.form.get('family_member_id') or None
    rtype        = request.form.get('report_type', 'General')
    description  = request.form.get('description', '')

    ai_summaries = [
        f"Report analyzed for {patient_name}. Key parameters appear within acceptable ranges. Detailed clinical review by a qualified physician is recommended.",
        f"Preliminary AI scan of {patient_name}'s {rtype} report: No critical anomalies flagged. One or more values near boundary thresholds — physician review advised.",
        f"AI summary for {patient_name}: {rtype} results suggest stable health indicators. Follow-up in 3 months recommended per standard protocol.",
    ]
    ai_summary = random.choice(ai_summaries)

    try:
        cur = get_db_cursor()
        cur.execute("""INSERT INTO reports
                        (user_id, patient_name, family_member_id, report_type,
                         filename, original_name, file_size, description, ai_summary)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (1, patient_name, member_id, rtype, fname,
                     f.filename, fsize, description, ai_summary))
        mysql.connection.commit()
        cur.close()
        flash("Report uploaded and AI summary generated.", "success")
    except Exception as e:
        flash(f"Upload error: {e}", "danger")

    return redirect(url_for('reports'))


@app.route('/reports/download/<int:rid>')
def reports_download(rid):
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM reports WHERE id=%s AND user_id=1", (rid,))
        rpt = cur.fetchone()
        cur.close()
        if rpt:
            return send_from_directory(UPLOAD_FOLDER_REPORTS, rpt['filename'],
                                       as_attachment=True,
                                       download_name=rpt.get('original_name', rpt['filename']))
        flash("Report not found.", "warning")
    except Exception as e:
        flash(f"Download error: {e}", "danger")
    return redirect(url_for('reports'))


@app.route('/reports/delete/<int:rid>', methods=['POST'])
def reports_delete(rid):
    try:
        cur = get_db_cursor()
        cur.execute("SELECT filename FROM reports WHERE id=%s AND user_id=1", (rid,))
        row = cur.fetchone()
        if row:
            fpath = os.path.join(UPLOAD_FOLDER_REPORTS, row['filename'])
            if os.path.exists(fpath):
                os.remove(fpath)
            cur.execute("DELETE FROM reports WHERE id=%s", (rid,))
            mysql.connection.commit()
            flash("Report deleted.", "info")
        cur.close()
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for('reports'))


@app.route('/insights')
def insights():
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        cur.execute("SELECT * FROM family_members WHERE user_id=1")
        members = cur.fetchall()
        cur.close()
    except Exception:
        members = []

    ai_data = generate_ai_insights(members)
    summary = ai_health_summary(members)

    # Weekly scores
    week_labels  = [(datetime.today() - timedelta(days=i)).strftime('%a') for i in range(6, -1, -1)]
    health_scores = [random.randint(68, 88) for _ in range(7)]

    return render_template('insights.html',
                           ai_data=ai_data, summary=summary,
                           members=members, alert_count=alert_count,
                           week_labels=json.dumps(week_labels),
                           health_scores=json.dumps(health_scores))


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    alert_count = get_unread_alert_count()
    try:
        cur = get_db_cursor()
        if request.method == 'POST':
            data = request.form
            cur.execute("""UPDATE users SET name=%s, phone=%s, dob=%s,
                           blood_group=%s, height_cm=%s, weight_kg=%s, address=%s
                           WHERE id=1""",
                        (data.get('name'), data.get('phone'),
                         data.get('dob') or None, data.get('blood_group'),
                         data.get('height_cm') or None, data.get('weight_kg') or None,
                         data.get('address')))
            mysql.connection.commit()
            cur.close()
            flash("Profile updated successfully.", "success")
            return redirect(url_for('profile'))

        cur.execute("SELECT * FROM users WHERE id=1")
        user = cur.fetchone()
        cur.execute("SELECT * FROM emergency_contacts WHERE user_id=1")
        contacts = cur.fetchall()
        cur.close()
    except Exception as e:
        user = {'name': 'Bhanu Chaudhary', 'email': 'bhanuhaudhary534@gmail.com'}
        contacts = []
        flash(f"Database error: {e}", "warning")

    return render_template('profile.html', user=user, contacts=contacts, alert_count=alert_count)


@app.route('/alerts/mark-read', methods=['POST'])
def mark_alerts_read():
    try:
        cur = get_db_cursor()
        cur.execute("UPDATE health_alerts SET is_read=TRUE WHERE user_id=1")
        mysql.connection.commit()
        cur.close()
    except Exception:
        pass
    return redirect(request.referrer or url_for('dashboard'))


@app.route('/uploads/camera/<path:filename>')
def serve_camera_file(filename):
    return send_from_directory(UPLOAD_FOLDER_CAMERA, filename)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
