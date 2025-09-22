class TranspositionTable:
    def __init__(self):
        """
        Inicijalizuje transpozicionu tabelu kao rečnik.
        """
        self.table = {}  # Koristi rečnik za čuvanje stanja
        
    def reset(self):
        """
        Resetuje transpozicionu tabelu.
        """
        self.table = {}

    def put(self, key, value, depth, best_move):
        """
        Čuva vrednosti za zadati ključ (state).
        """
        # Skladišti stanje (state) kao ključ
       
        self.table[key] = {'value': value, 'depth': depth, 'best_move': best_move}  # Svi podaci se čuvaju


    def get(self, key):
        """
        Dohvata vrednosti za zadati ključ (state). Vraća None ako ključ ne postoji.
        """
        entry = self.table.get(key, None)
        
        return entry
    def log_table(self):
        """
        Ispisuje sadržaj transpozicione tabele, uključujući vizualizaciju stanja.
        """
        print("[INFO] Popunjeni unosi transpozicione tabele:")
        for key, entry in self.table.items():
            print(f"State:\n{key}")  # Ispisuje vizualni prikaz stanja
            print(f"Value: {entry['value']}, Depth: {entry['depth']}, Best Move: {entry['best_move']}")