from flask import Flask, render_template_string, request

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Высчитывание энергии ТЭС</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; margin: 20px; color: #333; }
        .container { background: white; padding: 25px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); max-width: 900px; margin: 0 auto; }
        h1 { color: #2c3e50; text-align: center; border-bottom: 2px solid #34495e; padding-bottom: 10px; }
        .grid { display: flex; gap: 20px; }
        .col { flex: 1; background: #fafafa; padding: 15px; border-radius: 8px; border: 1px solid #eee; }
        .form-group { margin-bottom: 12px; }
        label { display: block; font-weight: bold; margin-bottom: 5px; font-size: 14px; }
        input { width: 90%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
        button { width: 100%; padding: 12px; background: #27ae60; color: white; border: none; font-size: 16px; font-weight: bold; border-radius: 4px; cursor: pointer; }
        .box-result { margin-top: 20px; padding: 15px; border-radius: 6px; }
        .profit { background: #d4edda; border-left: 6px solid #28a745; color: #155724; }
        .loss { background: #f8d7da; border-left: 6px solid #dc3545; color: #721c24; }
    </style>
</head>
<body>

<div class="container">
    <h1>Высчитывание энергии ТЭС</h1>
    
    <div class="grid">
        <div class="col">
            <form method="POST">
                <label>Объем нефти (Литры):</label>
                <div class="form-group"><input type="number" name="L1" placeholder="Утро" value="{{ L1 }}" required></div>
                <div class="form-group"><input type="number" name="L2" placeholder="Обед" value="{{ L2 }}" required></div>
                <div class="form-group"><input type="number" name="L3" placeholder="Вечер" value="{{ L3 }}" required></div>
                <div class="form-group"><input type="number" name="L4" placeholder="Ночь" value="{{ L4 }}" required></div>
                
                <label>Цена сырья (Тенге/Литр):</label>
                <input type="number" name="cena" value="{{ cena }}" required>
                
                <label style="margin-top:10px;">Тариф (Тенге за кВт·ч):</label>
                <input type="number" name="tarif" value="{{ tarif }}" required>
                
                <button type="submit" style="margin-top:15px;">Рассчитать энергию и доход</button>
            </form>
        </div>

        <div class="col">
            {% if calculated %}
                <canvas id="energyChart" style="max-height: 250px;"></canvas>
                
                <div class="box-result {% if pribyl >= 0 %}profit{% else %}loss{% endif %}">
                    <p>Энергия за сутки: <b>{{ e_day }} кВт·ч</b></p>
                    <p>Энергия за год: <b>{{ e_year }} кВт·ч</b></p>
                    <hr>
                    <p>Затраты: <b>{{ zatraty }} ₸</b> | Доход: <b>{{ dohod }} ₸</b></p>
                    <p style="font-size: 18px;"><b>Прибыль: {{ pribyl }} Тенге</b></p>
                    <p><small>{{ status }}</small></p>
                </div>
            {% else %}
                <p style="text-align:center; color:gray; padding-top:100px;">Введите данные для построения графика и расчета окупаемости ТЭС</p>
            {% endif %}
        </div>
    </div>
</div>

{% if calculated %}
<script>
    var ctx = document.getElementById('energyChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Утро', 'Обед', 'Вечер', 'Ночь'],
            datasets: [{
                label: 'Выработка энергии (кВт·ч)',
                data: [{{ e1 }}, {{ e2 }}, {{ e3 }}, {{ e4 }}],
                backgroundColor: '#3498db'
            }]
        }
    });
</script>
{% endif %}
</body>
</html>
"""
from flask import Flask, render_template_string, request

app = Flask(name)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Высчитывание энергии ТЭС</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; margin: 20px; color: #333; }
        .container { background: white; padding: 25px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); max-width: 900px; margin: 0 auto; }
        h1 { color: #2c3e50; text-align: center; border-bottom: 2px solid #34495e; padding-bottom: 10px; }
        .grid { display: flex; gap: 20px; }
        .col { flex: 1; background: #fafafa; padding: 15px; border-radius: 8px; border: 1px solid #eee; }
        .form-group { margin-bottom: 12px; }
        label { display: block; font-weight: bold; margin-bottom: 5px; font-size: 14px; }
        input { width: 90%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
        button { width: 100%; padding: 12px; background: #27ae60; color: white; border: none; font-size: 16px; font-weight: bold; border-radius: 4px; cursor: pointer; }
        .box-result { margin-top: 20px; padding: 15px; border-radius: 6px; }
        .profit { background: #d4edda; border-left: 6px solid #28a745; color: #155724; }
        .loss { background: #f8d7da; border-left: 6px solid #dc3545; color: #721c24; }
    </style>
</head>
<body>

<div class="container">
    <h1>Высчитывание энергии ТЭС</h1>
    
    <div class="grid">
        <div class="col">
            <form method="POST">
                <label>Объем нефти (Литры):</label>
                <div class="form-group"><input type="number" name="L1" placeholder="Утро" value="{{ L1 }}" required></div>
                <div class="form-group"><input type="number" name="L2" placeholder="Обед" value="{{ L2 }}" required></div>
                <div class="form-group"><input type="number" name="L3" placeholder="Вечер" value="{{ L3 }}" required></div>
                <div class="form-group"><input type="number" name="L4" placeholder="Ночь" value="{{ L4 }}" required></div>
                
                <label>Цена сырья (Тенге/Литр):</label>
                <input type="number" name="cena" value="{{ cena }}" required>
                
                <label style="margin-top:10px;">Тариф (Тенге за кВт·ч):</label>
                <input type="number" name="tarif" value="{{ tarif }}" required>
                
                <button type="submit" style="margin-top:15px;">Рассчитать энергию и доход</button>
            </form>
        </div>

        <div class="col">
            {% if calculated %}
                <canvas id="energyChart" style="max-height: 250px;"></canvas>
                
                <div class="box-result {% if pribyl >= 0 %}profit{% else %}loss{% endif %}">
                    <p>Энергия за сутки: <b>{{ e_day }} кВт·ч</b></p>
                    <p>Энергия за год: <b>{{ e_year }} кВт·ч</b></p>
                    <hr>
                    <p>Затраты: <b>{{ zatraty }} ₸</b> | Доход: <b>{{ dohod }} ₸</b></p>
                    <p style="font-size: 18px;"><b>Прибыль: {{ pribyl }} Тенге</b></p>
                    <p><small>{{ status }}</small></p>
                </div>
            {% else %}
                <p style="text-align:center; color:gray; padding-top:100px;">Введите данные для построения графика и расчета окупаемости ТЭС</p>
            {% endif %}
        </div>
    </div>
</div>

{% if calculated %}
<script>
    var ctx = document.getElementById('energyChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Утро', 'Обед', 'Вечер', 'Ночь'],
            datasets: [{
                label: 'Выработка энергии (кВт·ч)',
                data: [{{ e1 }}, {{ e2 }}, {{ e3 }}, {{ e4 }}],
                backgroundColor: '#3498db'
            }]
        }
    });
</script>
{% endif %}
</body>
</html>
"""
