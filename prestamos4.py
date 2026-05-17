from datetime import datetime, timedelta
import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec


class SistemaPrestamos:
    def __init__(self):
        self.clientes = []
        self.prestamos = []
        self.pagos = []

    def registrar_prestamo(self):
        print("\n--- REGISTRO DE NUEVO PRÉSTAMO ---")

        nombre = input("Nombre del cliente: ").strip()
        dni = input("DNI del cliente: ").strip()
        codigo = f"CLI-{len(self.clientes) + 1:03d}"

        while True:
            try:
                monto = int(input("Monto a prestar (Debe ser mayor o igual a 100): "))
                if monto >= 100:
                    break
                print(" Error: El monto debe ser mayor o igual a 100.")
            except ValueError:
                print(" Error: Ingrese un número entero válido.")

        if monto >= 500:
            tasa_interes = 0.02
            descripcion_tasa = "2% de interés (aplica para montos iguales o mayores a S/. 500)"
        else:
            tasa_interes = 0.01
            descripcion_tasa = "1% de interés (aplica para montos menores a S/. 500)"

        print("\nModalidades disponibles:")
        print("1. Pago Diario (22 días)")
        print("2. Pago Semanal (4 semanas)")
        print("3. Pago Mensual (cuotas mensuales)")

        while True:
            opcion = input("Seleccione modalidad (1-3): ").strip()
            if opcion in ["1", "2", "3"]:
                break
            print(" Opción inválida. Seleccione una opción entre 1 y 3.")

        fecha_prestamo = datetime.now()
        factor = monto / 1000
        meses_pago = 1

        if opcion == "1":
            modalidad = "Diario"
            dias_vencimiento = 22
            tasa_diaria = 0.005
            monto_total = monto + (monto * tasa_diaria * dias_vencimiento)
            cuota_base = monto_total / dias_vencimiento
            descripcion_interes = (
                f"Interés diario del 0.5% aplicado por cada día. "
                f"Total calculado para {dias_vencimiento} días. {descripcion_tasa}. "
                f"Penalidad: +1 cuota si pasa los {dias_vencimiento} días; +1 cuota por mes extra."
            )
            saldo_pendiente = monto_total

        elif opcion == "2":
            modalidad = "Semanal"
            dias_vencimiento = 28
            tasa_semanal = 0.03
            monto_total = monto + (monto * tasa_semanal * 4)
            cuota_base = monto_total / 4
            descripcion_interes = (
                f"Interés semanal del 3% aplicado por cada semana. "
                f"Total calculado para 4 semanas. {descripcion_tasa}. "
                f"Cuotas semanales de S/. {cuota_base:.2f}. "
                f"Penalidad: +50 soles a los 30 días; +cuota diaria base por mes extra."
            )
            saldo_pendiente = monto_total

        else:
            modalidad = "Mensual"
            while True:
                try:
                    meses_pago = int(input("¿En cuántos meses desea pagar? (Mínimo 1 mes): "))
                    if meses_pago >= 1:
                        break
                    print(" Debe seleccionar al menos 1 mes.")
                except ValueError:
                    print(" Ingrese un número entero válido.")

            dias_vencimiento = meses_pago * 30
            monto_con_interes = monto + (monto * tasa_interes)
            cuota_base = monto_con_interes / meses_pago
            descripcion_interes = (
                f"Interés del {tasa_interes*100}% aplicado. {descripcion_tasa}. "
                f"Total a pagar: S/. {monto_con_interes:.2f}. "
                f"Cuotas mensuales de S/. {cuota_base:.2f} por {meses_pago} meses."
            )
            saldo_pendiente = monto_con_interes

        fecha_vencimiento = fecha_prestamo + timedelta(days=dias_vencimiento)

        self.clientes.append({"codigo": codigo, "nombre": nombre, "dni": dni})
        self.prestamos.append({
            "codigo_cli": codigo,
            "fecha_prestamo": fecha_prestamo,
            "monto_prestado": monto,
            "modalidad": modalidad,
            "meses_pago": meses_pago,
            "tasa_interes": tasa_interes,
            "descripcion_interes": descripcion_interes,
            "fecha_vencimiento": fecha_vencimiento,
            "estado": "ACTIVO",
            "saldo_pendiente": saldo_pendiente,
            "factor_escala": factor,
        })

        print(f"\n Préstamo registrado con éxito. Código de cliente: {codigo}")
        print(f"   Monto total a pagar: S/. {saldo_pendiente:.2f}")
        print(f"   Fecha límite: {fecha_vencimiento.strftime('%Y-%m-%d')}")
        if modalidad == "Mensual":
            print(f"   Se pagará en {meses_pago} cuotas mensuales de S/. {cuota_base:.2f}")

    # -------------------------------------------------------------------------
    def registrar_pago_simulado(self):
        if not self.prestamos:
            print("\n No hay préstamos registrados.")
            return

        print("\n--- SIMULACIÓN DE CIERRE Y PAGO TOTAL ---")
        prestamos_activos = [p for p in self.prestamos if p["estado"] == "ACTIVO"]
        if not prestamos_activos:
            print("\n No hay préstamos activos para pagar.")
            return

        for i, p in enumerate(prestamos_activos):
            cli = next(c for c in self.clientes if c["codigo"] == p["codigo_cli"])
            if p["modalidad"] == "Mensual":
                print(f"{i+1}. {cli['nombre']} | {p['codigo_cli']} | S/. {p['monto_prestado']} | {p['modalidad']} | {p['meses_pago']} meses")
            else:
                print(f"{i+1}. {cli['nombre']} | {p['codigo_cli']} | S/. {p['monto_prestado']} | {p['modalidad']}")

        while True:
            try:
                idx = int(input("Seleccione el préstamo a pagar: ")) - 1
                if 0 <= idx < len(prestamos_activos):
                    prestamo = prestamos_activos[idx]
                    break
                print(" Selección fuera de rango.")
            except ValueError:
                print(" Ingrese un número válido.")

        print(f"\n Fecha de préstamo:    {prestamo['fecha_prestamo'].strftime('%Y-%m-%d')}")
        print(f" Fecha de vencimiento: {prestamo['fecha_vencimiento'].strftime('%Y-%m-%d')}")

        while True:
            try:
                dias_reales = int(input("¿A los cuántos días de la fecha de préstamo terminó de pagar?: "))
                if dias_reales > 0:
                    break
                print(" Ingrese un número mayor a 0.")
            except ValueError:
                print(" Ingrese un número entero válido.")

        fecha_termino = prestamo["fecha_prestamo"] + timedelta(days=dias_reales)
        dias_limite = (prestamo["fecha_vencimiento"] - prestamo["fecha_prestamo"]).days
        dias_demora = max(0, dias_reales - dias_limite)

        monto_total_pagar = 0
        factor = prestamo["factor_escala"]

        if prestamo["modalidad"] == "Diario":
            monto_total_pagar = 22 * (50 * factor)
            if dias_reales > dias_limite:
                meses_extra = (dias_demora // 30) + 1
                monto_total_pagar += (50 * factor) * meses_extra

        elif prestamo["modalidad"] == "Semanal":
            monto_total_pagar = (300 + 300 + 300 + 250) * factor
            if dias_reales > 30:
                monto_total_pagar += 50
                meses_extra = dias_demora // 30
                if meses_extra > 0:
                    monto_total_pagar += meses_extra * (50 * factor)

        elif prestamo["modalidad"] == "Mensual":
            monto_base = prestamo["monto_prestado"]
            tasa = prestamo["tasa_interes"]
            monto_total_pagar = monto_base + (monto_base * tasa)
            if dias_reales > dias_limite:
                meses_extra = (dias_demora // 30) + 1
                monto_total_pagar += meses_extra * (monto_base * 0.05)

        self.pagos.append({
            "codigo_cli": prestamo["codigo_cli"],
            "fecha_voucher": fecha_termino.strftime("%Y-%m-%d"),
            "monto_voucher": monto_total_pagar,
            "hora_voucher": datetime.now().strftime("%H:%M:%S"),
            "dias_abono": dias_reales,
            "cantidad_abono": monto_total_pagar,
            "fecha_termino": fecha_termino.strftime("%Y-%m-%d"),
            "dias_demora": dias_demora,
        })

        prestamo["estado"] = "PAGADO"
        print(f"\n Deuda liquidada con éxito por un total de S/. {monto_total_pagar:.2f}")
        if dias_demora > 0:
            print(f" Se registró un atraso de {dias_demora} días, con penalidades incluidas.")

    # -------------------------------------------------------------------------
    def mostrar_reporte_tablas(self):
        if not self.prestamos:
            print("\n No hay datos en el sistema para mostrar.")
            return

        print("\n=================================== LISTA DE PRÉSTAMOS ===================================")

        for indice, prestamo in enumerate(self.prestamos, start=1):
            cli = next(c for c in self.clientes if c["codigo"] == prestamo["codigo_cli"])
            pago = next((pag for pag in self.pagos if pag["codigo_cli"] == prestamo["codigo_cli"]), None)

            print(f"\n PRÉSTAMO N° {indice}")
            print(f"  Datos del cliente:")
            print(f"    - Código: {cli['codigo']}")
            print(f"    - Nombre: {cli['nombre']}")
            print(f"    - DNI:    {cli['dni']}")
            print(f"  Datos del préstamo:")
            print(f"    - Fecha de registro:   {prestamo['fecha_prestamo'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"    - Monto prestado:      S/. {prestamo['monto_prestado']:.2f}")
            print(f"    - Modalidad:           {prestamo['modalidad']}")
            if prestamo["modalidad"] == "Mensual":
                print(f"    - Plazo:               {prestamo['meses_pago']} meses")
                cuota_mensual = prestamo['saldo_pendiente'] / prestamo['meses_pago']
                print(f"    - Cuota mensual aprox: S/. {cuota_mensual:.2f}")
            print(f"    - Tasa de interés:     {prestamo['tasa_interes']*100}%")
            print(f"    - Fecha límite:        {prestamo['fecha_vencimiento'].strftime('%Y-%m-%d')}")
            print(f"    - Estado:              {prestamo['estado']}")
            print(f"    - Detalle intereses:   {prestamo['descripcion_interes']}")

            if pago:
                print(f"  Datos de pago:")
                print(f"    - Fecha de pago:       {pago['fecha_voucher']} {pago['hora_voucher']}")
                print(f"    - Monto total pagado:  S/. {pago['monto_voucher']:.2f}")
                print(f"    - Días hasta el pago:  {pago['dias_abono']} días")
                print(f"    - Días de atraso:      {pago['dias_demora']} días")
                print(f"    - Fecha finalización:  {pago['fecha_termino']}")
            else:
                print("  Pago: Pendiente")

            print("-" * 80)

    # =========================================================================
    # Reporte gráfico con Matplotlib — Préstamos vs Modalidad
    # =========================================================================
    def generar_reporte_grafico(self):
        """Genera y guarda un reporte PNG con 4 gráficos matplotlib:
          1. Barras verticales  — cantidad de préstamos por modalidad
          2. Barras horizontales — monto total prestado por modalidad
          3. Donut chart         — distribución porcentual
          4. Barras apiladas     — activos vs pagados por modalidad
        """
        if not self.prestamos:
            print("\n No hay préstamos registrados para generar el reporte.")
            return

        # ── Estadísticas ──────────────────────────────────────────────────────
        modalidades = ["Diario", "Semanal", "Mensual"]
        conteo  = {m: 0   for m in modalidades}
        montos  = {m: 0.0 for m in modalidades}
        activos = {m: 0   for m in modalidades}
        pagados = {m: 0   for m in modalidades}

        for p in self.prestamos:
            m = p["modalidad"]
            conteo[m]  += 1
            montos[m]  += p["monto_prestado"]
            if p["estado"] == "ACTIVO":
                activos[m] += 1
            else:
                pagados[m] += 1

        total_prestamos = len(self.prestamos)
        total_monto     = sum(p["monto_prestado"] for p in self.prestamos)
        total_activos   = sum(1 for p in self.prestamos if p["estado"] == "ACTIVO")
        total_pagados   = total_prestamos - total_activos
        fecha_reporte   = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        vals_conteo  = [conteo[m]  for m in modalidades]
        vals_montos  = [montos[m]  for m in modalidades]
        vals_activos = [activos[m] for m in modalidades]
        vals_pagados = [pagados[m] for m in modalidades]
        colores = ["#388bfd", "#2ea043", "#d29922"]   # Diario · Semanal · Mensual

        # ── Figura ────────────────────────────────────────────────────────────
        plt.style.use("dark_background")
        fig = plt.figure(figsize=(14, 9))
        fig.patch.set_facecolor("#0d1117")
        gs = GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.35)

        fig.suptitle(
            f"Reporte de Préstamos por Modalidad\n"
            f"Total: {total_prestamos}  |  Activos: {total_activos}  |  "
            f"Pagados: {total_pagados}  |  Monto total: S/. {total_monto:,.2f}  |  {fecha_reporte}",
            fontsize=9.5, color="#7d8590", y=0.98, linespacing=1.7,
        )

        AX_BG   = "#161b22"
        AX_GRID = "#30363d"
        TEXTO   = "#e6edf3"
        MUTED   = "#7d8590"

        def estilo_ax(ax, titulo):
            ax.set_facecolor(AX_BG)
            ax.set_title(titulo, color=TEXTO, fontsize=10.5, fontweight="bold", pad=10)
            ax.tick_params(colors=MUTED)
            for spine in ax.spines.values():
                spine.set_color(AX_GRID)
                spine.set_linewidth(0.6)
            ax.grid(axis="y", color=AX_GRID, linewidth=0.6, linestyle="--")
            ax.set_axisbelow(True)

        # ── Gráfico 1: Barras verticales — Cantidad ───────────────────────────
        ax1 = fig.add_subplot(gs[0, 0])
        bars1 = ax1.bar(
            modalidades, vals_conteo,
            color=colores, width=0.5,
            zorder=3, edgecolor="#0d1117", linewidth=0.8,
        )
        estilo_ax(ax1, "Cantidad de Préstamos por Modalidad")
        ax1.set_ylabel("N° de préstamos", color=MUTED, fontsize=9)
        ax1.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
        ax1.set_xticklabels(modalidades, color=TEXTO)
        max_c = max(vals_conteo) if any(vals_conteo) else 1
        for bar, val in zip(bars1, vals_conteo):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max_c * 0.03,
                str(val),
                ha="center", va="bottom",
                color=TEXTO, fontsize=11, fontweight="bold",
            )

        # ── Gráfico 2: Barras horizontales — Monto ────────────────────────────
        ax2 = fig.add_subplot(gs[0, 1])
        bars2 = ax2.barh(
            modalidades, vals_montos,
            color=colores, height=0.5,
            zorder=3, edgecolor="#0d1117", linewidth=0.8,
        )
        estilo_ax(ax2, "Monto Total Prestado por Modalidad (S/.)")
        ax2.set_xlabel("Monto (S/.)", color=MUTED, fontsize=9)
        ax2.grid(axis="x", color=AX_GRID, linewidth=0.6, linestyle="--")
        ax2.grid(axis="y", color="none")
        ax2.tick_params(axis="y", colors=TEXTO)
        max_m = max(vals_montos) if any(vals_montos) else 1
        for bar, val in zip(bars2, vals_montos):
            ax2.text(
                bar.get_width() + max_m * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"S/. {val:,.2f}",
                ha="left", va="center",
                color=TEXTO, fontsize=8.5, fontweight="bold",
            )
        ax2.set_xlim(0, max_m * 1.30)

        # ── Gráfico 3: Donut — Distribución porcentual ────────────────────────
        ax3 = fig.add_subplot(gs[1, 0])
        ax3.set_facecolor(AX_BG)
        no_vacios = [(v, m, c) for v, m, c in zip(vals_conteo, modalidades, colores) if v > 0]
        if no_vacios:
            pie_vals, pie_labels, pie_cols = zip(*no_vacios)
            wedges, texts, autotexts = ax3.pie(
                pie_vals,
                labels=pie_labels,
                colors=pie_cols,
                autopct="%1.1f%%",
                startangle=90,
                pctdistance=0.78,
                wedgeprops={"width": 0.55, "edgecolor": "#0d1117", "linewidth": 1.5},
            )
            for t in texts:
                t.set_color(TEXTO)
                t.set_fontsize(9.5)
            for at in autotexts:
                at.set_color("#0d1117")
                at.set_fontsize(8.5)
                at.set_fontweight("bold")
            ax3.text(
                0, 0, f"{total_prestamos}\ntotal",
                ha="center", va="center",
                color=TEXTO, fontsize=12, fontweight="bold", linespacing=1.4,
            )
        else:
            ax3.text(0, 0, "Sin datos", ha="center", va="center", color=MUTED)
        ax3.set_title("Distribución Porcentual de Préstamos",
                      color=TEXTO, fontsize=10.5, fontweight="bold", pad=10)

        # ── Gráfico 4: Barras apiladas — Activos vs Pagados ───────────────────
        ax4 = fig.add_subplot(gs[1, 1])
        ax4.bar(
            modalidades, vals_activos,
            color="#56d364", width=0.5, label="Activos",
            zorder=3, edgecolor="#0d1117", linewidth=0.8,
        )
        ax4.bar(
            modalidades, vals_pagados,
            bottom=vals_activos,
            color="#388bfd", width=0.5, label="Pagados",
            zorder=3, edgecolor="#0d1117", linewidth=0.8,
        )
        estilo_ax(ax4, "Estado de Préstamos por Modalidad")
        ax4.set_ylabel("N° de préstamos", color=MUTED, fontsize=9)
        ax4.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
        ax4.set_xticklabels(modalidades, color=TEXTO)
        leyenda = [
            mpatches.Patch(color="#56d364", label="Activos"),
            mpatches.Patch(color="#388bfd", label="Pagados"),
        ]
        ax4.legend(handles=leyenda, facecolor=AX_BG, edgecolor=AX_GRID,
                   labelcolor=TEXTO, fontsize=8.5, loc="upper right")
        max_t = max(vals_conteo) if any(vals_conteo) else 1
        for i, (a, p) in enumerate(zip(vals_activos, vals_pagados)):
            total_barra = a + p
            if total_barra > 0:
                ax4.text(
                    i, total_barra + max_t * 0.03, str(total_barra),
                    ha="center", va="bottom",
                    color=TEXTO, fontsize=11, fontweight="bold",
                )

        # ── Guardar PNG ───────────────────────────────────────────────────────
        nombre_archivo = f"reporte_prestamos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        ruta_archivo   = os.path.join(os.getcwd(), nombre_archivo)
        plt.savefig(ruta_archivo, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.show()
        plt.close()

        print(f"\n Reporte generado exitosamente.")
        print(f"   Archivo guardado: {nombre_archivo}")
        print(f"   Ruta completa:    {ruta_archivo}")
        print("\n--- Resumen rápido ---")
        for m in modalidades:
            print(f"  {m:<10}: {conteo[m]} préstamos | S/. {montos[m]:,.2f} en total")


# =============================================================================
# MENÚ DEL SISTEMA
# =============================================================================
def menu():
    sistema = SistemaPrestamos()
    while True:
        print("\n===  SISTEMA DE PRÉSTAMOS — BIENVENIDO ===")
        print("1. Registrar nuevo préstamo")
        print("2. Registrar pago / Simular liquidación")
        print("3. Mostrar tablas de control")
        print("4. Reporte de Prestamos por Modalidad")
        print("5. Salir")

        opcion = input("Seleccione una opción: ").strip()
        if opcion == "1":
            sistema.registrar_prestamo()
        elif opcion == "2":
            sistema.registrar_pago_simulado()
        elif opcion == "3":
            sistema.mostrar_reporte_tablas()
        elif opcion == "4":
            sistema.generar_reporte_grafico()
        elif opcion == "5":
            print("\n Saliendo del sistema... ¡Gracias!")
            break
        else:
            print(" Opción inválida. Intente de nuevo.")


if __name__ == "__main__":
    menu()