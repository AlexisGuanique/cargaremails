#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplicación GUI para cargar emails desde un archivo .txt a la base de datos remota
Uso: python3 app_gui.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import requests
import os
from threading import Thread
import json

# =============================================================================
# CONFIGURACIÓN - MODIFICA ESTOS VALORES SEGÚN TUS NECESIDADES
# =============================================================================

# ID del usuario en la base de datos remota
USER_ID = 2

# Token de acceso para la API
ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6Imx1aXMudmFsZGVycmFtYSIsImV4cCI6MTc2MTkzNzA3NH0.d2HS20Avl_O154cdAaf9b3vTodbjtx-8vdBaZEbKPaw"

# =============================================================================


class EmailUploaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📧 Cargador de Emails")
        self.root.geometry("800x700")
        
        # Configuración por defecto
        self.selected_file = None
        
        # Crear interfaz
        self.crear_interfaz()
    
    def crear_interfaz(self):
        # Frame principal con padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid weights para redimensionar
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Título
        title_label = ttk.Label(main_frame, text="📧 Cargador de Emails", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Mostrar configuración actual
        info_label = ttk.Label(main_frame, text=f"👤 Usuario ID: {USER_ID} | Token configurado", 
                               foreground="gray", font=("Arial", 9))
        info_label.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        # ========== SELECCIÓN DE ARCHIVO ==========
        file_frame = ttk.LabelFrame(main_frame, text="📁 Seleccionar Archivo", padding="10")
        file_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(0, weight=1)
        
        # Botón para buscar archivo
        ttk.Button(file_frame, text="📂 Buscar Archivo .txt", 
                  command=self.seleccionar_archivo).grid(row=0, column=0, pady=5)
        
        # Etiqueta del archivo seleccionado
        self.file_label = ttk.Label(file_frame, text="Ningún archivo seleccionado", 
                                    foreground="gray")
        self.file_label.grid(row=1, column=0, pady=5)
        
        # ========== BOTÓN DE CARGA ==========
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.cargar_button = ttk.Button(button_frame, text="🚀 Cargar Emails", 
                                        command=self.cargar_emails,
                                        style="Accent.TButton")
        self.cargar_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="🧹 Limpiar Log", 
                  command=self.limpiar_log).pack(side=tk.LEFT, padx=5)
        
        # ========== ÁREA DE LOG ==========
        log_frame = ttk.LabelFrame(main_frame, text="📋 Registro de Actividad", padding="10")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, 
                                                   wrap=tk.WORD, state=tk.DISABLED,
                                                   font=("Courier", 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Barra de progreso
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
    
    def seleccionar_archivo(self):
        """Abre el diálogo para seleccionar archivo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de emails",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            self.selected_file = archivo
            self.file_label.config(text=os.path.basename(archivo), foreground="green")
            self.log(f"📁 Archivo seleccionado: {os.path.basename(archivo)}")
    
    def log(self, mensaje):
        """Añade un mensaje al área de log"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, mensaje + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def limpiar_log(self):
        """Limpia el área de log"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def cargar_emails(self):
        """Inicia la carga de emails en un hilo separado"""
        if not self.selected_file:
            messagebox.showwarning("Advertencia", "Por favor selecciona un archivo primero.")
            return
        
        # Deshabilitar botón durante la carga
        self.cargar_button.config(state=tk.DISABLED)
        self.progress_bar.start(10)
        
        # Limpiar log anterior
        self.limpiar_log()
        self.log("🚀 Iniciando carga de emails...")
        self.log("=" * 50)
        self.log(f"👤 Usuario ID: {USER_ID}")
        self.log(f"🔑 Token: {ACCESS_TOKEN[:20]}...")
        self.log("")
        
        # Ejecutar en hilo separado para no bloquear la UI
        thread = Thread(target=self.procesar_emails, args=(USER_ID, ACCESS_TOKEN))
        thread.daemon = True
        thread.start()
    
    def procesar_emails(self, user_id, access_token):
        """Procesa los emails del archivo"""
        try:
            # Leer emails del archivo
            emails = []
            with open(self.selected_file, 'r', encoding='utf-8') as f:
                for line in f:
                    email = line.strip()
                    if email and not email.startswith('#') and '@' in email:
                        emails.append(email)
            
            if not emails:
                self.log("❌ Error: No se encontraron emails válidos en el archivo")
                self.finalizar_carga()
                return
            
            self.log(f"📧 Emails encontrados: {len(emails)}")
            self.log(f"👤 Usuario ID: {user_id}")
            self.log(f"🌐 Enviando a la base de datos remota...")
            self.log("")
            
            # Preparar datos para la API
            url = f"http://35.209.237.44/api/emails/save/{user_id}"
            headers = {'Content-Type': 'application/json'}
            
            # Enviar emails en lotes de 100
            batch_size = 100
            total_batches = (len(emails) + batch_size - 1) // batch_size
            total_saved = 0
            total_recycled = 0
            total_restarted = 0
            total_available = 0
            total_invalid = 0
            
            self.log(f"📦 Enviando en {total_batches} lotes...")
            self.log("")
            
            for i in range(0, len(emails), batch_size):
                batch_emails = emails[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                
                self.log(f"📤 Lote {batch_num}/{total_batches}: {len(batch_emails)} emails...")
                
                data = {
                    "access_token": access_token,
                    "emails": batch_emails
                }
                
                try:
                    response = requests.post(url, json=data, headers=headers, timeout=30)
                    
                    if response.status_code in [200, 201]:
                        try:
                            response_data = response.json()
                            batch_saved = response_data.get('saved_count', 0)
                            batch_recycled = response_data.get('recycled_count', 0)
                            batch_restarted = response_data.get('restarted_count', 0)
                            batch_available = response_data.get('available_count', 0)
                            batch_invalid = response_data.get('invalid_format_count', 0)
                            
                            total_saved += batch_saved
                            total_recycled += batch_recycled
                            total_restarted += batch_restarted
                            total_available += batch_available
                            total_invalid += batch_invalid
                            
                            self.log(f"✅ Lote {batch_num} procesado:")
                            self.log(f"   - Nuevos: {batch_saved}")
                            self.log(f"   - Reciclados: {batch_recycled}")
                            self.log(f"   - Reiniciados: {batch_restarted}")
                            self.log(f"   - Disponibles: {batch_available}")
                            if batch_invalid > 0:
                                self.log(f"   - Inválidos: {batch_invalid}")
                            self.log("")
                            
                        except Exception as e:
                            self.log(f"⚠️ Lote {batch_num}: Error al procesar respuesta: {e}")
                            self.log(f"✅ Lote {batch_num} enviado: {len(batch_emails)} emails")
                            total_saved += len(batch_emails)
                    else:
                        self.log(f"❌ Error en lote {batch_num}")
                        self.log(f"Status Code: {response.status_code}")
                        self.log(f"Response: {response.text[:200]}")
                        self.finalizar_carga()
                        return
                        
                except Exception as e:
                    self.log(f"❌ Error al enviar lote {batch_num}: {e}")
                    self.finalizar_carga()
                    return
            
            # Mostrar resumen final
            self.log("=" * 50)
            self.log("📊 RESUMEN FINAL:")
            self.log(f"✅ Emails guardados: {total_saved}")
            if total_recycled > 0:
                self.log(f"♻️  Emails reciclados: {total_recycled}")
            if total_restarted > 0:
                self.log(f"🔄 Emails reiniciados: {total_restarted}")
            if total_available > 0:
                self.log(f"📋 Emails ya disponibles: {total_available}")
            if total_invalid > 0:
                self.log(f"⚠️  Emails con formato inválido: {total_invalid}")
            
            total_processed = total_saved + total_recycled + total_restarted + total_available
            self.log(f"📈 Total procesados: {total_processed}")
            
            messagebox.showinfo("Éxito", f"¡Proceso completado!\n\nEmails guardados: {total_saved}\nTotal procesados: {total_processed}")
            
        except Exception as e:
            self.log(f"❌ Error inesperado: {e}")
            messagebox.showerror("Error", f"Se produjo un error:\n{e}")
        finally:
            self.finalizar_carga()
    
    def finalizar_carga(self):
        """Finaliza la carga y restaura el botón"""
        self.progress_bar.stop()
        self.cargar_button.config(state=tk.NORMAL)
        self.log("")
        self.log("🏁 Proceso finalizado")


def main():
    root = tk.Tk()
    app = EmailUploaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

