from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# KNOWLEDGE BASE: Database Gizi Lengkap (25 Item)
def load_food_list():
    data = [
        ["White Rice (Cooked)", 73, 45, 205, 4.3],
        ["Brown Rice (Cooked)", 55, 23, 111, 2.6],
        ["Oatmeal (Cooked)", 51, 27, 150, 5.0],
        ["White Bread (1 slice)", 75, 15, 80, 2.5],
        ["Whole Wheat Bread", 54, 12, 70, 3.5],
        ["Instant Noodles (1 pack)", 72, 52, 380, 8.0],
        ["Cornflakes", 81, 24, 100, 2.0],
        ["Quinoa (Cooked)", 53, 39, 222, 8.0],
        ["Spaghetti (White)", 71, 43, 220, 8.0],
        ["Sweet Potato (Boiled)", 63, 20, 86, 1.6],
        ["Mashed Potatoes", 83, 35, 210, 4.0],
        ["Banana (Ripe)", 62, 27, 105, 1.3],
        ["Apple (with skin)", 36, 14, 52, 0.3],
        ["Watermelon", 76, 8, 30, 0.6],
        ["Dates (Dried)", 103, 75, 280, 2.5],
        ["Broccoli (Steamed)", 10, 7, 34, 2.8],
        ["Spinach (Raw)", 15, 1, 7, 0.9],
        ["Lentils (Cooked)", 32, 20, 116, 9.0],
        ["Chickpeas (Boiled)", 28, 27, 164, 8.9],
        ["Yogurt (Plain, Low Fat)", 35, 12, 100, 10.0],
        ["Donut (Glazed)", 75, 52, 452, 4.9],
        ["Pizza (Cheese, 1 slice)", 60, 30, 285, 12.0],
        ["Cauliflower Rice", 15, 5, 25, 2.0],
        ["Ice Cream (Vanilla)", 61, 24, 207, 3.5],
        ["French Fries", 75, 48, 312, 3.4]
    ]
    return pd.DataFrame(data, columns=['food_name', 'gi_index', 'carbs', 'calories', 'protein'])

@app.route('/', methods=['GET', 'POST'])
def index():
    # FAKTA AWAL: Keadaan default saat aplikasi dibuka
    d = {
        'name': "", 'height': "", 'weight': "", 'age': "", 'sugar': "",
        'diabetes_type': "", 'allergies': "",
        'tab': 'monitoring', 'show_popup': False, 
        'bmi': "0.0", 'tdee': "0", 'carb_limit': "0", 'protein_limit': "0",
        'glucose_status': "NORMAL", 'selected_food': None
    }

    if request.method == 'POST':
        # Menangkap Input dari Form
        d['name'] = request.form.get('name', "")
        d['height'] = request.form.get('height', "")
        d['weight'] = request.form.get('weight', "")
        d['age'] = request.form.get('age', "")
        d['sugar'] = request.form.get('sugar', "")
        d['diabetes_type'] = request.form.get('diabetes_type', "")
        d['allergies'] = request.form.get('allergies', "")
        d['tab'] = request.form.get('tab', 'monitoring')
        
        # Logika tombol Dismiss Alert (Arahkan kembali ke tab Food Checker)
        if request.form.get('action') == 'dismiss':
            d['show_popup'] = False
            d['tab'] = 'food'

        # INFERENCE ENGINE: Proses Kalkulasi Medis
        try:
            if d['height'] and d['weight']:
                h, w = float(d['height']), float(d['weight'])
                bmi_val = round(w / ((h/100)**2), 1)
                d['bmi'] = str(bmi_val)
                # Rumus TDEE & Gizi otomatis
                t_val = int(w * 30.7)
                d['tdee'] = f"{t_val:,}"
                d['carb_limit'] = str(round((0.45 * t_val) / 4, 1))
                d['protein_limit'] = str(round((0.20 * t_val) / 4, 1))
            
            if d['sugar']:
                sugar_val = int(d['sugar'])
                d['glucose_status'] = "HIGH" if sugar_val > 180 else "NORMAL"
                
                # Logika Pilihan Makanan & Rule Keselamatan
                food_choice = request.form.get('food_choice')
                if food_choice:
                    df = load_food_list()
                    selected = df[df['food_name'] == food_choice].iloc[0].to_dict()
                    d['selected_food'] = selected
                    # Safety Rule: Jika Gula > 180 DAN GI Makanan > 70
                    if d['tab'] == 'food' and selected['gi_index'] > 70 and sugar_val > 180 and request.form.get('action') != 'dismiss':
                        d['show_popup'] = True
        except ValueError: pass

    # Urutkan daftar makanan secara abjad untuk dropdown yang rapi
    df_food = load_food_list()
    foods = sorted(df_food['food_name'].tolist())
    
    return render_template('index.html', d=d, foods=foods)

if __name__ == '__main__':
    app.run(debug=True)