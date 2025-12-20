"""
Utility functions for BMI calculations and categorization
"""

def get_bmi_category(bmi):
    """Get BMI category with color, status, and recommendations"""
    if bmi < 16.0:
        return {
            'status': 'Sangat Kurus',
            'emoji': '🔴',
            'color': (220, 53, 69),  # danger
            'recommendation': 'Segera konsultasi ke dokter!',
            'motivation': 'Kesehatan adalah prioritas utama, jangan ragu cari bantuan profesional.'
        }
    elif bmi < 17.0:
        return {
            'status': 'Kurus',
            'emoji': '🟠',
            'color': (255, 107, 107),
            'recommendation': 'Perlu menambah berat badan',
            'motivation': 'Setiap langkah kecil menuju berat ideal sangat berarti!'
        }
    elif bmi < 18.5:
        return {
            'status': 'Kurus',
            'emoji': '🟡',
            'color': (255, 193, 7),  # warning
            'recommendation': 'Tambah asupan nutrisi',
            'motivation': 'Konsistensi adalah kunci! Jangan menyerah pada tujuan sehatmu.'
        }
    elif bmi < 25.0:
        return {
            'status': 'Normal',
            'emoji': '🟢',
            'color': (40, 167, 69),  # success
            'recommendation': 'Pertahankan pola hidup sehat',
            'motivation': 'Luar biasa! Berat badanmu sudah ideal. Tetap jaga ya!'
        }
    elif bmi < 30.0:
        return {
            'status': 'Overweight',
            'emoji': '🟠',
            'color': (255, 193, 7),  # warning
            'recommendation': 'Kurangi berat badan secara bertahap',
            'motivation': 'Kamu bisa! Mulai dengan langkah kecil dan tetap semangat.'
        }
    elif bmi < 35.0:
        return {
            'status': 'Obesitas I',
            'emoji': '🟠',
            'color': (255, 107, 107),
            'recommendation': 'Konsultasi dengan ahli gizi',
            'motivation': 'Perubahan dimulai dari keputusan hari ini. Kamu mampu!'
        }
    elif bmi < 40.0:
        return {
            'status': 'Obesitas II',
            'emoji': '🔴',
            'color': (220, 53, 69),  # danger
            'recommendation': 'Segera konsultasi ke dokter!',
            'motivation': 'Jangan menyerah, kesehatanmu sangat berharga untuk diperjuangkan.'
        }
    else:
        return {
            'status': 'Obesitas III',
            'emoji': '🔴',
            'color': (220, 53, 69),  # danger
            'recommendation': 'Sangat perlu penanganan medis!',
            'motivation': 'Ambil tindakan sekarang demi masa depan yang lebih sehat.'
        }


def calculate_ideal_weight(height, gender):
    """Calculate ideal weight based on height and gender"""
    if gender == 'Laki-laki':
        return 50 + 0.9 * (height - 152) if height >= 152 else 50 - 0.9 * (152 - height)
    else:
        return 45.5 + 0.9 * (height - 152) if height >= 152 else 45.5 - 0.9 * (152 - height)


def calculate_normal_range(height):
    """Calculate normal weight range (BMI 18.5-25)"""
    height_m = height / 100
    min_weight = 18.5 * (height_m ** 2)
    max_weight = 25.0 * (height_m ** 2)
    return (min_weight, max_weight)
