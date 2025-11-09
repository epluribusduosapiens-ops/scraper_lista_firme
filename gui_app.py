"""
Interfață grafică pentru Lead Generator
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import webbrowser
from datetime import datetime
import os

from leadgen.crawler_listafirme import ListaFirmeCrawler
from leadgen.exporter import DataExporter


class LeadGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lead Generator - WebClinix")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        # Maximizează fereastra
        self.root.state('zoomed')
        
        # Variabile
        self.crawler = None
        self.companies = []
        self.is_running = False
        
        # Configurare stiluri
        self.setup_styles()
        
        # Creează interfața
        self.create_widgets()
        
        # INCARCA AUTOMAT companiile din checkpoint la pornire
        self.load_companies_from_checkpoint()
        
    def setup_styles(self):
        """Configurează stilurile pentru interfață"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Stiluri personalizate
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Subtitle.TLabel', font=('Arial', 10), foreground='#7f8c8d')
        style.configure('Success.TButton', background='#27ae60', foreground='white')
        style.configure('Danger.TButton', background='#e74c3c', foreground='white')
        
    def create_widgets(self):
        """Creează toate widget-urile interfaței"""
        
        # Header
        header_frame = tk.Frame(self.root, bg='#3498db', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="Lead Generator - WebClinix",
            font=('Arial', 20, 'bold'),
            bg='#3498db',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Main container
        main_container = ttk.Frame(self.root, padding="20")
        main_container.pack(fill='both', expand=True)
        
        # Left panel - Setări
        left_panel = ttk.LabelFrame(main_container, text="Setari Crawling", padding="15")
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        # Număr companii
        ttk.Label(left_panel, text="Număr companii:").grid(row=0, column=0, sticky='w', pady=5)
        self.num_companies_var = tk.StringVar(value="50")
        num_entry = ttk.Entry(left_panel, textvariable=self.num_companies_var, width=15)
        num_entry.grid(row=0, column=1, sticky='w', pady=5)
        
        # Rate limit
        ttk.Label(left_panel, text="Delay între cereri (s):").grid(row=1, column=0, sticky='w', pady=5)
        self.rate_limit_var = tk.StringVar(value="2.0")
        rate_entry = ttk.Entry(left_panel, textvariable=self.rate_limit_var, width=15)
        rate_entry.grid(row=1, column=1, sticky='w', pady=5)
        
        # Timeout
        ttk.Label(left_panel, text="Timeout (s):").grid(row=2, column=0, sticky='w', pady=5)
        self.timeout_var = tk.StringVar(value="30")
        timeout_entry = ttk.Entry(left_panel, textvariable=self.timeout_var, width=15)
        timeout_entry.grid(row=2, column=1, sticky='w', pady=5)
        
        # Butoane control
        button_frame = ttk.Frame(left_panel)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        self.start_button = tk.Button(
            button_frame,
            text="START CRAWLING",
            command=self.start_crawling,
            bg='#27ae60',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        )
        self.start_button.pack(pady=5)
        
        self.stop_button = tk.Button(
            button_frame,
            text="STOP",
            command=self.stop_crawling,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 12, 'bold'),
            width=20,
            height=2,
            cursor='hand2',
            state='disabled'
        )
        self.stop_button.pack(pady=5)
        
        # Statistici
        stats_frame = ttk.LabelFrame(left_panel, text="Statistici", padding="10")
        stats_frame.grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
        
        self.stats_text = tk.Text(stats_frame, height=8, width=30, font=('Courier', 9))
        self.stats_text.pack()
        self.update_stats()
        
        # Export buttons
        export_frame = ttk.LabelFrame(left_panel, text="Export", padding="10")
        export_frame.grid(row=5, column=0, columnspan=2, sticky='ew', pady=10)
        
        ttk.Button(
            export_frame,
            text="Export CSV",
            command=self.export_csv
        ).pack(fill='x', pady=2)
        
        ttk.Button(
            export_frame,
            text="Export JSON",
            command=self.export_json
        ).pack(fill='x', pady=2)
        
        ttk.Button(
            export_frame,
            text="Deschide folder",
            command=self.open_folder
        ).pack(fill='x', pady=2)
        
        # Right panel - Container pentru rezultate și terminal
        right_container = ttk.Frame(main_container)
        right_container.grid(row=0, column=1, sticky='nsew')
        
        # Rezultate (sus)
        right_panel = ttk.LabelFrame(right_container, text="Companii Colectate", padding="15")
        right_panel.pack(fill='both', expand=True, pady=(0, 10))
        
        # Terminal (jos)
        terminal_panel = ttk.LabelFrame(right_container, text="Terminal Live", padding="15")
        terminal_panel.pack(fill='both', expand=False, pady=(0, 0))
        
        # Terminal text widget
        terminal_frame = ttk.Frame(terminal_panel)
        terminal_frame.pack(fill='both', expand=True)
        
        terminal_scroll = ttk.Scrollbar(terminal_frame)
        terminal_scroll.pack(side='right', fill='y')
        
        self.terminal_text = tk.Text(
            terminal_frame,
            height=12,
            bg='#1e1e1e',
            fg='#00ff00',
            font=('Consolas', 9),
            yscrollcommand=terminal_scroll.set,
            state='disabled'
        )
        self.terminal_text.pack(side='left', fill='both', expand=True)
        terminal_scroll.config(command=self.terminal_text.yview)
        
        # Tag-uri pentru culori
        self.terminal_text.tag_config('info', foreground='#00ff00')
        self.terminal_text.tag_config('success', foreground='#00ff00', font=('Consolas', 9, 'bold'))
        self.terminal_text.tag_config('error', foreground='#ff0000')
        self.terminal_text.tag_config('warning', foreground='#ffaa00')
        
        # Mesaj inițial
        self.log_terminal("Lead Generator - WebClinix", 'success')
        self.log_terminal("Gata de pornire. Click pe START CRAWLING pentru a începe.", 'info')
        self.log_terminal("=" * 80, 'info')
        
        # Treeview pentru rezultate
        tree_frame = ttk.Frame(right_panel)
        tree_frame.pack(fill='both', expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('name', 'email', 'website', 'city', 'phone'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        # Definire coloane
        self.tree.heading('name', text='Nume Companie')
        self.tree.heading('email', text='Email')
        self.tree.heading('website', text='Website')
        self.tree.heading('city', text='Oraș')
        self.tree.heading('phone', text='Telefon')
        
        self.tree.column('name', width=200)
        self.tree.column('email', width=180)
        self.tree.column('website', width=200)
        self.tree.column('city', width=100)
        self.tree.column('phone', width=100)
        
        # Pack treeview
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click pentru deschidere link-uri
        self.tree.bind('<Double-1>', self.on_double_click)
        
        # Context menu
        self.create_context_menu()
        
        # Status bar
        status_frame = tk.Frame(self.root, bg='#ecf0f1', height=30)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text="Gata de pornire",
            bg='#ecf0f1',
            fg='#2c3e50',
            font=('Arial', 9)
        )
        self.status_label.pack(side='left', padx=10)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            status_frame,
            variable=self.progress_var,
            mode='determinate',
            length=200
        )
        self.progress_bar.pack(side='right', padx=10)
        
        # Configure grid weights
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=3)
        main_container.grid_columnconfigure(0, weight=1)
    
    def create_context_menu(self):
        """Creează meniu contextual pentru treeview"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Copiaza Email", command=self.copy_email)
        self.context_menu.add_command(label="Deschide Website", command=self.open_website)
        self.context_menu.add_command(label="Deschide Profil", command=self.open_profile)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Sterge", command=self.delete_item)
        
        self.tree.bind('<Button-3>', self.show_context_menu)
    
    def show_context_menu(self, event):
        """Afișează meniul contextual"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def copy_email(self):
        """Copiază email-ul în clipboard"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            email = item['values'][1]
            self.root.clipboard_clear()
            self.root.clipboard_append(email)
            self.update_status(f"Email copiat: {email}")
    
    def open_website(self):
        """Deschide website-ul în browser"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            website = item['values'][2]
            webbrowser.open(website)
            self.update_status(f"Deschis: {website}")
    
    def open_profile(self):
        """Deschide profilul companiei"""
        selection = self.tree.selection()
        if selection:
            idx = self.tree.index(selection[0])
            if idx < len(self.companies):
                profile_url = self.companies[idx]['profile_url']
                webbrowser.open(profile_url)
                self.update_status(f"Deschis profil")
    
    def delete_item(self):
        """Șterge item-ul selectat"""
        selection = self.tree.selection()
        if selection:
            idx = self.tree.index(selection[0])
            self.tree.delete(selection[0])
            if idx < len(self.companies):
                del self.companies[idx]
            self.update_stats()
    
    def on_double_click(self, event):
        """Handler pentru double-click pe item"""
        region = self.tree.identify_region(event.x, event.y)
        if region == 'cell':
            column = self.tree.identify_column(event.x)
            if column == '#3':  # Website column
                self.open_website()
    
    def log_terminal(self, message, tag='info'):
        """Adaugă mesaj în terminal"""
        self.terminal_text.config(state='normal')
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.terminal_text.insert('end', f"[{timestamp}] {message}\n", tag)
        self.terminal_text.see('end')
        self.terminal_text.config(state='disabled')
    
    def update_status(self, message):
        """Actualizează bara de status"""
        self.status_label.config(text=message)
        self.log_terminal(message, 'info')
    
    def load_companies_from_checkpoint(self):
        """Incarca automat companiile din baza de date la pornirea aplicatiei"""
        import os
        import json
        
        # Incarca din leads_database.json (baza de date permanenta)
        if not os.path.exists('leads_database.json'):
            self.log_terminal("Baza de date noua - start fresh", 'info')
            return
        
        try:
            with open('leads_database.json', 'r', encoding='utf-8') as f:
                saved_companies = json.load(f)
            
            if saved_companies:
                self.companies = saved_companies.copy()
                
                # Incarca in treeview
                for company in saved_companies:
                    self.add_company_to_tree(company)
                
                # Update statistici
                self.update_stats()
                
                # Log
                self.log_terminal(
                    f"Incarcat automat {len(saved_companies)} companii din baza de date", 
                    'success'
                )
            else:
                self.log_terminal("Baza de date goala", 'info')
                
        except Exception as e:
            self.log_terminal(f"Eroare la incarcare baza de date: {e}", 'error')
    
    def save_companies_to_database(self):
        """Salveaza companiile in baza de date permanenta"""
        import json
        
        try:
            with open('leads_database.json', 'w', encoding='utf-8') as f:
                json.dump(self.companies, f, ensure_ascii=False, indent=2)
            
            self.log_terminal(f"Salvat {len(self.companies)} companii in baza de date", 'success')
            return True
        except Exception as e:
            self.log_terminal(f"Eroare la salvare baza de date: {e}", 'error')
            return False
    
    def update_stats(self):
        """Actualizează statisticile"""
        self.stats_text.delete('1.0', tk.END)
        
        stats_text = f"""
Companii colectate: {len(self.companies)}

Status: {'Running' if self.is_running else 'Stopped'}

Ultima actualizare:
{datetime.now().strftime('%H:%M:%S')}
        """
        
        self.stats_text.insert('1.0', stats_text.strip())
    
    def add_company_to_tree(self, company):
        """Adaugă o companie în treeview"""
        self.tree.insert('', 'end', values=(
            company['name'],
            company['email'],
            company['website'],
            company['city'],
            company['phone']
        ))
        
        # Auto-scroll la ultimul item
        children = self.tree.get_children()
        if children:
            self.tree.see(children[-1])
    
    def start_crawling(self):
        """Pornește crawling-ul într-un thread separat"""
        if self.is_running:
            messagebox.showwarning("Atenție", "Crawling-ul este deja pornit!")
            return
        
        try:
            num_companies = int(self.num_companies_var.get())
            rate_limit = float(self.rate_limit_var.get())
            timeout = int(self.timeout_var.get())
            
            if num_companies <= 0:
                messagebox.showerror("Eroare", "Numărul de companii trebuie să fie pozitiv!")
                return
            
        except ValueError:
            messagebox.showerror("Eroare", "Valori invalide! Verifică setările.")
            return
        
        # Confirmă dacă sunt multe companii
        if num_companies > 100:
            result = messagebox.askyesno(
                "Confirmare",
                f"Vrei să colectezi {num_companies} companii?\n"
                f"Timpul estimat: ~{num_companies * rate_limit / 60:.0f} minute"
            )
            if not result:
                return
        
        # NU resetează companiile - păstrează cele existente!
        # Companiile noi se vor adăuga la cele existente
        
        # Clear doar terminal pentru log-uri noi
        self.terminal_text.config(state='normal')
        self.terminal_text.delete('1.0', tk.END)
        self.terminal_text.config(state='disabled')
        
        # Actualizează UI
        self.is_running = True
        self.start_button.config(
            state='disabled',
            bg='#95a5a6',
            text="CRAWLING..."
        )
        self.stop_button.config(state='normal')
        self.progress_var.set(0)
        
        # Log start
        self.log_terminal("=" * 80, 'success')
        self.log_terminal(f"START CRAWLING", 'success')
        self.log_terminal(f"Target: {num_companies} companii", 'info')
        self.log_terminal(f"Rate limit: {rate_limit}s între cereri", 'info')
        self.log_terminal(f"Timeout: {timeout}s", 'info')
        self.log_terminal("=" * 80, 'success')
        self.log_terminal("", 'info')
        
        self.update_status("Crawling în desfășurare...")
        
        # Pornește thread-ul
        thread = threading.Thread(
            target=self.crawl_thread,
            args=(num_companies, rate_limit, timeout),
            daemon=True
        )
        thread.start()
    
    def crawl_thread(self, num_companies, rate_limit, timeout):
        """Thread pentru crawling cu feedback live"""
        try:
            # Log inițializare
            self.root.after(0, self.log_terminal, "Initializare crawler...", 'info')
            
            self.crawler = ListaFirmeCrawler(
                rate_limit=rate_limit,
                max_retries=3,
                timeout=timeout
            )
            
            self.root.after(0, self.log_terminal, "Crawler inițializat", 'success')
            
            # Verifica daca exista checkpoint si sincronizeaza cu crawler-ul
            import os
            import json
            
            if os.path.exists('crawler_checkpoint.json'):
                try:
                    with open('crawler_checkpoint.json', 'r', encoding='utf-8') as f:
                        checkpoint_data = json.load(f)
                    
                    # Sincronizeaza visited_urls cu crawler-ul
                    visited_urls = set(checkpoint_data.get('visited_urls', []))
                    self.crawler.visited_urls = visited_urls
                    
                    current_count = len(self.companies)
                    self.root.after(0, self.log_terminal, 
                        f"Continuare din checkpoint - {current_count} companii, {len(visited_urls)} pagini vizitate", 'warning')
                    
                    # Update progress bar cu companiile existente
                    if current_count > 0:
                        progress = (current_count / num_companies) * 100
                        self.root.after(0, self.progress_var.set, progress)
                except Exception as e:
                    self.root.after(0, self.log_terminal, f"Eroare la incarcare checkpoint: {e}", 'error')
            else:
                self.root.after(0, self.log_terminal, "Start NOU - cautare pagini pe listafirme.ro...", 'info')
            
            self.root.after(0, self.log_terminal, "Start crawl real...", 'success')
            self.root.after(0, self.log_terminal, "", 'info')
            
            # Crawl real cu callback pentru progress
            def on_company_found(company_data, current, total):
                """Callback când găsim o companie"""
                # Verifică dacă crawling-ul a fost oprit
                if not self.is_running:
                    return False  # Oprește crawler-ul
                
                # Verifică duplicate (compară după email sau profile_url)
                is_duplicate = False
                for existing in self.companies:
                    if (existing.get('email') == company_data.get('email') or 
                        existing.get('profile_url') == company_data.get('profile_url')):
                        is_duplicate = True
                        self.root.after(0, self.log_terminal, 
                            f"SKIP duplicate: {company_data['name']}", 'warning')
                        break
                
                if not is_duplicate:
                    # Adaugă compania în lista
                    self.companies.append(company_data)
                    
                    # Log compania
                    self.root.after(0, self.log_terminal, 
                        f"{len(self.companies)}/{total}: {company_data['name']}", 'success')
                    
                    # Adaugă în treeview
                    self.root.after(0, self.add_company_to_tree, company_data)
                    
                    # Salvează în baza de date la fiecare 5 companii
                    if len(self.companies) % 5 == 0:
                        self.root.after(0, self.save_companies_to_database)
                
                # Update progress bar
                progress = (len(self.companies) / total) * 100
                self.root.after(0, self.progress_var.set, progress)
                
                return True  # Continuă crawler-ul
            
            # Crawl-ul adaugă companiile prin callback
            # NU suprascrie self.companies!
            crawled_companies = self.crawler.crawl_auto(
                max_companies=num_companies,
                progress_callback=on_company_found
            )
            
            # Adaugă orice companii care nu au fost adăugate prin callback
            for company in crawled_companies:
                if company not in self.companies:
                    self.companies.append(company)
            
            # Log rezultate
            stats = self.crawler.get_stats()
            self.root.after(0, self.log_terminal, "", 'info')
            self.root.after(0, self.log_terminal, "=" * 80, 'success')
            self.root.after(0, self.log_terminal, "STATISTICI CRAWL", 'success')
            self.root.after(0, self.log_terminal, "=" * 80, 'success')
            self.root.after(0, self.log_terminal, f"Pagini crawl-uite: {stats['pages_crawled']}", 'info')
            self.root.after(0, self.log_terminal, f"Companii găsite: {stats['companies_found']}", 'info')
            self.root.after(0, self.log_terminal, f"Companii valide: {stats['companies_with_email_and_website']}", 'success')
            self.root.after(0, self.log_terminal, f"Companii skip-uite: {stats['companies_skipped']}", 'warning')
            self.root.after(0, self.log_terminal, f"Erori: {stats['errors']}", 'error' if stats['errors'] > 0 else 'info')
            self.root.after(0, self.log_terminal, "=" * 80, 'success')
            
            # Finalizare
            self.root.after(0, self.crawling_finished, True)
            
        except Exception as e:
            self.root.after(0, self.log_terminal, f"EROARE: {str(e)}", 'error')
            self.root.after(0, self.crawling_finished, False, str(e))
    
    def crawling_finished(self, success, error_msg=None):
        """Callback când crawling-ul s-a terminat"""
        self.is_running = False
        self.start_button.config(
            state='normal',
            bg='#27ae60',
            text="START CRAWLING"
        )
        self.stop_button.config(state='disabled')
        self.progress_var.set(100)
        
        if success:
            # Salveaza automat companiile in baza de date
            self.save_companies_to_database()
            
            self.log_terminal("", 'info')
            self.log_terminal("=" * 80, 'success')
            self.log_terminal("CRAWLING COMPLET!", 'success')
            self.log_terminal(f"Total companii colectate: {len(self.companies)}", 'success')
            self.log_terminal("Companii salvate automat in baza de date", 'success')
            self.log_terminal("=" * 80, 'success')
            self.log_terminal("", 'info')
            self.log_terminal("Poti exporta datele folosind butoanele Export CSV/JSON", 'info')
            
            self.update_status(f"Complet! {len(self.companies)} companii colectate si salvate")
            self.update_stats()
            messagebox.showinfo(
                "Succes",
                f"Crawling complet!\n\n"
                f"Companii colectate: {len(self.companies)}\n\n"
                f"Companiile au fost salvate automat.\n"
                f"Poți exporta datele în CSV sau JSON."
            )
        else:
            self.log_terminal("", 'error')
            self.log_terminal("=" * 80, 'error')
            self.log_terminal(f"CRAWLING EȘUAT: {error_msg}", 'error')
            self.log_terminal("=" * 80, 'error')
            
            self.update_status(f"Eroare: {error_msg}")
            messagebox.showerror("Eroare", f"Crawling eșuat:\n{error_msg}")
        
        if self.crawler:
            self.crawler.close()
    
    def stop_crawling(self):
        """Oprește crawling-ul"""
        if self.is_running:
            result = messagebox.askyesno(
                "Confirmare",
                "Vrei să oprești crawling-ul?\n"
                "Companiile colectate până acum vor fi salvate automat."
            )
            if result:
                self.is_running = False
                
                # Resetează butoanele
                self.start_button.config(
                    state='normal',
                    bg='#27ae60',
                    text="START CRAWLING"
                )
                self.stop_button.config(state='disabled')
                
                # Salveaza automat companiile in baza de date
                self.save_companies_to_database()
                
                self.update_status("Oprit de utilizator - companii salvate")
                self.log_terminal("Crawling oprit - companii salvate in baza de date", 'warning')
    
    def export_csv(self):
        """Exportă în CSV"""
        if not self.companies:
            messagebox.showwarning("Atenție", "Nu există date de exportat!")
            self.log_terminal("Nu exista date de exportat!", 'warning')
            return
        
        filename = f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self.log_terminal(f"Export CSV în curs: {filename}", 'info')
        
        exporter = DataExporter()
        success = exporter.export_csv(self.companies, filename)
        
        if success:
            self.log_terminal(f"Export CSV reușit: {filename}", 'success')
            self.log_terminal(f"   Locație: {os.path.abspath(filename)}", 'info')
            messagebox.showinfo("Succes", f"Export CSV reușit!\n\nFișier: {filename}")
            self.update_status(f"Export CSV: {filename}")
        else:
            self.log_terminal(f"Export CSV eșuat!", 'error')
            messagebox.showerror("Eroare", "Export CSV eșuat!")
    
    def export_json(self):
        """Exportă în JSON"""
        if not self.companies:
            messagebox.showwarning("Atenție", "Nu există date de exportat!")
            self.log_terminal("Nu exista date de exportat!", 'warning')
            return
        
        filename = f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.log_terminal(f"Export JSON în curs: {filename}", 'info')
        
        exporter = DataExporter()
        success = exporter.export_json(self.companies, filename)
        
        if success:
            self.log_terminal(f"Export JSON reușit: {filename}", 'success')
            self.log_terminal(f"   Locație: {os.path.abspath(filename)}", 'info')
            messagebox.showinfo("Succes", f"Export JSON reușit!\n\nFișier: {filename}")
            self.update_status(f"Export JSON: {filename}")
        else:
            self.log_terminal(f"Export JSON eșuat!", 'error')
            messagebox.showerror("Eroare", "Export JSON eșuat!")
    
    def open_folder(self):
        """Deschide folderul cu rezultatele"""
        os.startfile(os.getcwd())


def main():
    root = tk.Tk()
    app = LeadGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

