import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
import os

# Lista de puntos específicos
PUNTOS = [1, 2, 5, 6, 7, 8, 11, 12, 13, 14, 17, 18, 19, 20, 23, 24, 25, 26, 29, 30, 31, 32, 35, 36]

VIDA_UTIL_MM = 7.0  # vida útil máxima desde el valor máximo de la primera 'inicial'

def calcular_rango(medidas):
    return max(medidas.values()) - min(medidas.values())

def ajustar_rango_proporcional(medidas, rango_max=0.1):
    min_val = min(medidas.values())
    max_val = max(medidas.values())
    rango_actual = max_val - min_val

    if rango_actual <= rango_max:
        return medidas, False

    escala = rango_max / rango_actual
    medidas_ajustadas = {
        punto: min_val + (valor - min_val) * escala
        for punto, valor in medidas.items()
    }
    return medidas_ajustadas, True

def obtener_ultima_etapa(filename):
    df = pd.read_csv(filename)
    etapas = df['etapa'].tolist()

    iniciales = [e for e in etapas if e.startswith('inicial')]
    maquilas = [e for e in etapas if e.startswith('maquinado')]

    num_inicial = max([int(e.split()[1]) for e in iniciales], default=0)
    num_maquinado = max([int(e.split()[1]) for e in maquilas], default=0)

    return num_inicial, num_maquinado, df

def obtener_valor_maximo_inicial1(df):
    inicial_1 = df[df['etapa'] == 'inicial 1']
    if inicial_1.empty:
        return None
    return inicial_1.iloc[0, 1:].max()

def guardar_etapa(filename, etapa, medidas_dict):
    medidas_df = pd.DataFrame([medidas_dict])
    medidas_df["etapa"] = etapa
    medidas_df = medidas_df[["etapa"] + [col for col in medidas_df.columns if col != "etapa"]]

    if os.path.exists(filename):
        existing_df = pd.read_csv(filename)
        nuevo_df = pd.concat([existing_df, medidas_df], ignore_index=True)
    else:
        nuevo_df = medidas_df

    nuevo_df.to_csv(filename, index=False)

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("📏 Registro de Medidas de Placas")
        self.root.geometry("1000x800")  # Aumentar tamaño de la ventana

        # Centrar la ventana
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

        # Estilo para widgets más grandes
        style = ttk.Style()
        style.configure("TLabel", font=("Arial", 14), padding=10)
        style.configure("TEntry", font=("Arial", 14))
        style.configure("TButton", font=("Arial", 16), padding=10)

        # Frame principal para centrar contenido
        main_frame = tk.Frame(root)
        main_frame.pack(expand=True, fill='both', padx=50, pady=50)

        # ID de la placa
        tk.Label(main_frame, text="🔹 ID o Nombre de la Placa:", font=("Arial", 16)).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.placa_id_entry = ttk.Entry(main_frame, font=("Arial", 14), width=30)
        self.placa_id_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

        # Frame para los puntos
        self.puntos_frame = tk.Frame(main_frame)
        self.puntos_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=20)

        self.entries = {}
        row = 0
        col = 0
        for punto in PUNTOS:
            tk.Label(self.puntos_frame, text=f"Punto {punto}:", font=("Arial", 14)).grid(row=row, column=col, sticky="w", padx=10, pady=5)
            entry = ttk.Entry(self.puntos_frame, font=("Arial", 14), width=12)
            entry.grid(row=row, column=col+1, sticky="ew", padx=10, pady=5)
            self.entries[punto] = entry

            col += 2
            if col >= 8:  # 4 columnas de pares label-entry para mejor distribución
                col = 0
                row += 1

        # Botón Guardar
        self.guardar_btn = ttk.Button(main_frame, text="💾 Guardar Medidas", command=self.guardar_medidas)
        self.guardar_btn.grid(row=2, column=0, columnspan=2, pady=30, sticky="ew", padx=50)

        # Configurar peso para centrar
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        self.puntos_frame.columnconfigure(0, weight=1)
        self.puntos_frame.columnconfigure(1, weight=1)
        self.puntos_frame.columnconfigure(2, weight=1)
        self.puntos_frame.columnconfigure(3, weight=1)

    def guardar_medidas(self):
        placa_id = self.placa_id_entry.get().strip()
        if not placa_id:
            messagebox.showerror("Error", "Ingresa el ID de la placa.")
            return

        medidas_mm = {}
        for punto, entry in self.entries.items():
            valor_str = entry.get().strip()
            if not valor_str:
                messagebox.showerror("Error", f"Ingresa valor para Punto {punto}.")
                return
            try:
                valor_in = float(valor_str)
                if valor_in < 1 or valor_in >= 8:
                    confirm = messagebox.askyesno("Advertencia", f"Valor en Punto {punto} es sospechoso (<1 o >=8 pulgadas). ¿Estás seguro?")
                    if not confirm:
                        return
                medidas_mm[punto] = valor_in * 25.4  # Conversión a mm
            except ValueError:
                messagebox.showerror("Error", f"Valor inválido en Punto {punto}. Debe ser un número.")
                return

        filename = f"registro_placa_{placa_id}.csv"

        if not os.path.exists(filename):
            # Primera vez: guardar como inicial 1
            guardar_etapa(filename, "inicial 1", medidas_mm)
            messagebox.showinfo("Éxito", "Primera medición registrada.")
            return

        num_inicial, num_maquinado, df = obtener_ultima_etapa(filename)
        max_inicial1 = obtener_valor_maximo_inicial1(df)

        if max_inicial1 is None:
            messagebox.showerror("Error", "No se encontró la etapa 'inicial 1'. Verifica el archivo.")
            return

        if num_inicial <= num_maquinado:
            # Siguiente etapa es inicial
            nueva_etapa = f"inicial {num_inicial + 1}"
            guardar_etapa(filename, nueva_etapa, medidas_mm)

            nueva_max = max(medidas_mm.values())
            reduccion = max_inicial1 - nueva_max
            info_msg = f"Reducción desde 'inicial 1': {reduccion:.4f} mm\n"

            if reduccion >= VIDA_UTIL_MM:
                info_msg += "La placa ha alcanzado su vida útil. No se puede continuar."
                messagebox.showwarning("Advertencia", info_msg)
                return

            # Evaluar rango
            rango_actual = calcular_rango(medidas_mm)
            if rango_actual > 0.1:
                info_msg += f"Rango actual: {rango_actual:.4f} mm (mayor a 0.1 mm). Aplicando ajuste proporcional.\n"
                medidas_ajustadas, _ = ajustar_rango_proporcional(medidas_mm)
                etapa_maquila = f"maquinado {num_maquinado + 1}"
                guardar_etapa(filename, etapa_maquila, medidas_ajustadas)
            else:
                info_msg += f"Rango actual: {rango_actual:.4f} mm (dentro del límite).\n"

            messagebox.showinfo("Éxito", info_msg)
        else:
            messagebox.showerror("Error", "Error en la secuencia de etapas. Verifica el archivo de la placa.")

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()