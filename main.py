import random
import copy

# =====================================================
# DATA & KONFIGURASI (Studi Kasus 10 Perawat, 30 Hari)
# =====================================================
EMPLOYEES = [f"P{i+1}" for i in range(10)]
SHIFTS = ["Pagi", "Siang", "Malam"]
DAYS = 30

# Kebutuhan minimal perawat per sif kerja harian
MIN_REQUIREMENTS = {
    "Pagi": 2,
    "Siang": 2,
    "Malam": 1
}

# =====================================================
# PARAMETER GENETIC ALGORITHM (Mengacu Andriansyah 2019)
# =====================================================
POP_SIZE = 80
MAX_GENERATION = 1000
MUTATION_RATE = 0.05
ELITE_SIZE = 10

# Bobot Penalti Aturan (P1 sampai P10)
PENALTY_P1  = 100  # Bobot paling tinggi karena ini Hard Constraint mutlak
PENALTY_P2  = 20
PENALTY_P3  = 20
PENALTY_P4  = 30
PENALTY_P5  = 20
PENALTY_P6  = 20
PENALTY_P7  = 30
PENALTY_P8  = 30
PENALTY_P9  = 20
PENALTY_P10 = 20

# =====================================================
# STRATEGI 1: INISIALISASI POPULASI (Mutually Exclusive)
# =====================================================
def random_chromosome():
    chromosome = []
    for d in range(DAYS):
        day_schedule = {shift: [] for shift in SHIFTS}
        available_employees = copy.deepcopy(EMPLOYEES)
        
        # Mengunci P1: Pegawai yang sudah diambil di sif tertentu tidak akan diambil lagi di sif lain pada hari yang sama
        for shift in SHIFTS:
            needed = MIN_REQUIREMENTS[shift]
            assigned = random.sample(available_employees, needed)
            day_schedule[shift] = assigned
            
            # Buang perawat yang sudah terjadwal hari ini dari daftar pool harian
            for emp in assigned:
                available_employees.remove(emp)
                
        chromosome.append(day_schedule)
    return chromosome

def initialize_population():
    return [random_chromosome() for _ in range(POP_SIZE)]

# =====================================================
# STRATEGI 2: HITUNG PENALTY (Multi-Constraint Scoring)
# =====================================================
def calculate_penalty(chromosome):
    penalty = 0

    NIGHT = SHIFTS.index("Malam")
    MORNING = SHIFTS.index("Pagi")
    AFTERNOON = SHIFTS.index("Siang")

    # Mapping jadwal per-orang per-hari untuk memudahkan pengecekan kriteria
    emp_schedule = {emp: [[] for _ in range(DAYS)] for emp in EMPLOYEES}

    for d in range(DAYS):
        for shift_index, shift in enumerate(SHIFTS):
            for emp in chromosome[d][shift]:
                emp_schedule[emp][d].append(shift_index)

    # --- P1: Satu pegawai hanya boleh masuk 1 sif per hari ---
    for emp in EMPLOYEES:
        for d in range(DAYS):
            if len(emp_schedule[emp][d]) > 1:
                penalty += PENALTY_P1

    # --- P2: Tidak boleh > 2 shift pagi berturut-turut ---
    for emp in EMPLOYEES:
        consecutive = 0
        for d in range(DAYS):
            if MORNING in emp_schedule[emp][d]:
                consecutive += 1
                if consecutive > 2: penalty += PENALTY_P2
            else: consecutive = 0

    # --- P3: Tidak boleh > 2 shift siang berturut-turut ---
    for emp in EMPLOYEES:
        consecutive = 0
        for d in range(DAYS):
            if AFTERNOON in emp_schedule[emp][d]:
                consecutive += 1
                if consecutive > 2: penalty += PENALTY_P3
            else: consecutive = 0

    # --- P4: Tidak boleh > 2 shift malam berturut-turut ---
    for emp in EMPLOYEES:
        consecutive = 0
        for d in range(DAYS):
            if NIGHT in emp_schedule[emp][d]:
                consecutive += 1
                if consecutive > 2: penalty += PENALTY_P4
            else: consecutive = 0

    # --- P5: Tidak boleh libur > 2 hari berturut-turut ---
    for emp in EMPLOYEES:
        consecutive_off = 0
        for d in range(DAYS):
            if len(emp_schedule[emp][d]) == 0:
                consecutive_off += 1
                if consecutive_off > 2: penalty += PENALTY_P5
            else: consecutive_off = 0

    # --- P6: Distribusi total shift malam harus merata ---
    night_counts = []
    for emp in EMPLOYEES:
        count = sum(1 for d in range(DAYS) if NIGHT in emp_schedule[emp][d])
        night_counts.append(count)
    avg_night = sum(night_counts) / len(night_counts)
    for count in night_counts:
        if abs(count - avg_night) > 1: penalty += PENALTY_P6

    # --- P7: Setelah 2 shift malam berturut-turut wajib libur ---
    for emp in EMPLOYEES:
        for d in range(DAYS - 2):
            if NIGHT in emp_schedule[emp][d] and NIGHT in emp_schedule[emp][d + 1]:
                if len(emp_schedule[emp][d + 2]) > 0: penalty += PENALTY_P7

    # --- P8: Setelah shift malam, besoknya dilarang masuk pagi/siang ---
    for emp in EMPLOYEES:
        for d in range(DAYS - 1):
            if NIGHT in emp_schedule[emp][d]:
                if MORNING in emp_schedule[emp][d + 1] or AFTERNOON in emp_schedule[emp][d + 1]:
                    penalty += PENALTY_P8

    # --- P9: Total beban kerja semua sif sebulan harus adil ---
    total_shift = []
    for emp in EMPLOYEES:
        total = sum(len(emp_schedule[emp][d]) for d in range(DAYS))
        total_shift.append(total)
    avg_total = sum(total_shift) / len(total_shift)
    for total in total_shift:
        if abs(total - avg_total) > 1: penalty += PENALTY_P9

    # --- P10: Minimal dapat 1 kali libur weekend per bulan ---
    weekends = [5, 6, 12, 13, 19, 20, 26, 27]  # Indeks hari sabtu & minggu
    for emp in EMPLOYEES:
        has_weekend_off = any(len(emp_schedule[emp][d]) == 0 for d in weekends if d < DAYS)
        if not has_weekend_off: penalty += PENALTY_P10

    return penalty

# =====================================================
# STRATEGI 3: FITNESS FUNCTION (Invers Scaling)
# =====================================================
def fitness(chromosome):
    penalty = calculate_penalty(chromosome)
    return 1 / (1 + penalty) * 10000

# =====================================================
# STRATEGI 4: SELEKSI ELITISME
# =====================================================
def elitist_selection(population):
    sorted_population = sorted(population, key=lambda c: fitness(c), reverse=True)
    return sorted_population[:ELITE_SIZE]

# =====================================================
# STRATEGI 5: ONE-POINT CROSSOVER (Perkawinan Silang)
# =====================================================
def crossover(parent1, parent2):
    cut = random.randint(1, DAYS - 1)
    child1 = copy.deepcopy(parent1[:cut]) + copy.deepcopy(parent2[cut:])
    child2 = copy.deepcopy(parent2[:cut]) + copy.deepcopy(parent1[cut:])
    return child1, child2

# =====================================================
# STRATEGI 6: RECIPROCAL EXCHANGE MUTATION (Penukaran Sif)
# =====================================================
def mutation(chromosome):
    chromosome = copy.deepcopy(chromosome)
    if random.random() < MUTATION_RATE:
        d = random.randint(0, DAYS - 1)
        s1, s2 = random.sample(SHIFTS, 2)
        
        # Menukar perawat antar sif di hari yang sama demi menjaga total kuota harian rumah sakit
        if chromosome[d][s1] and chromosome[d][s2]:
            i1 = random.randint(0, len(chromosome[d][s1]) - 1)
            i2 = random.randint(0, len(chromosome[d][s2]) - 1)
            chromosome[d][s1][i1], chromosome[d][s2][i2] = \
            chromosome[d][s2][i2], chromosome[d][s1][i1]
    return chromosome

# =====================================================
# ENGINE UTAMA ALGORITMA GENETIKA
# =====================================================
def genetic_algorithm():
    population = initialize_population()
    best_solution = None
    best_penalty = float("inf")

    print("Mulai Proses Optimasi Jadwal...\n")

    for generation in range(MAX_GENERATION):
        population = sorted(population, key=lambda c: fitness(c), reverse=True)
        current_best = population[0]
        current_penalty = calculate_penalty(current_best)

        if current_penalty < best_penalty:
            best_penalty = current_penalty
            best_solution = copy.deepcopy(current_best)

        # Cetak berkala tiap kelipatan 100 generasi
        if generation % 100 == 0:
            print(f"Generasi {generation:4d} | Penalty Terbaik: {best_penalty}")

        # Fitur potong kompas (Terminasi dini jika draf sudah sempurna)
        if best_penalty == 0:
            print(f"\nSolusi Sempurna Ditemukan Pada Generasi ke-{generation}!")
            break

        # Proses pembuatan generasi baru
        new_population = elitist_selection(population)
        while len(new_population) < POP_SIZE:
            parent1 = random.choice(population[:20])
            parent2 = random.choice(population[:20])
            
            child1, child2 = crossover(parent1, parent2)
            
            new_population.append(mutation(child1))
            if len(new_population) < POP_SIZE:
                new_population.append(mutation(child2))
                
        population = new_population

    # Cetak penutup generasi ke-1000 agar rapi di layar presentasi kelas
    print(f"Generasi 1000 | Penalty Terbaik: {best_penalty}")
    return best_solution, best_penalty

# =====================================================
# FUNGSI OUTPUT VISUALISASI JADWAL
# =====================================================
def print_schedule(chromosome):
    DAY_NAMES = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    print("\n" + "=" * 60)
    print("HASIL ALOKASI JADWAL SHIFT FINAL")
    print("=" * 60)
    for d in range(DAYS):
        day_name = DAY_NAMES[d % 7]
        print(f"Hari {d+1:2d} ({day_name:<7}) -> Pagi: {', '.join(chromosome[d]['Pagi'])} | Siang: {', '.join(chromosome[d]['Siang'])} | Malam: {', '.join(chromosome[d]['Malam'])}")

def print_summary(chromosome, penalty):
    print("\n" + "=" * 60)
    print("RANGKUMAN METRIK EVALUASI")
    print("=" * 60)
    print(f"Total Penalti Akhir : {penalty}")
    print(f"Nilai Fitness Final : {fitness(chromosome):.4f}")
    print("=" * 60)

# =====================================================
# RUNNER
# =====================================================
if __name__ == "__main__":
    # Mengunci seed random agar hasil eksperimen kamu bisa direplikasi ulang (konsisten angkanya)
    random.seed(42)
    
    best_solution, best_penalty = genetic_algorithm()
    print_schedule(best_solution)
    print_summary(best_solution, best_penalty)