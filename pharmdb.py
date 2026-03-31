# Duży projekt zaliczeniowy z ASD 2025
# PharmDB – system zarządzania i analizy leków

class PharmDB:
    # Klasa przechowująca kompleksową bazę danych leków oraz umożliwiająca analizę ich wzajemnych zależności.
    # System zapewnia efektywne odpowiedzi na zapytania dotyczące bezpieczeństwa przyjmowanych leków 
    # i optymalizacji ich doboru.
    #
    # Kazdy lek jest opisany następującymi atrybutami:
    # - id: unikalny identyfikator nadawany przez system (np. "D0001", "D0002")
    # - name: unikalna nazwa leku (np. "Apap", "Ibuprom")
    # - indications: lista wskazań terapeutycznych (chorób) wraz z poziomem skuteczności (skala 1-10)
    # - substitutes: lista leków, które mogą być zastąpione przez dany lek
    #               (jeśli lek A ma na liście substitutes lek B, oznacza to, że B może być zastąpiony przez A)
    # - side_effects: lista działań niepożądanych (nazwa objawu, poziom dolegliwości 1-3, częstotliwość)

    def __init__(self):
        # Inicjalizuje bazę danych leków oraz odpowiednie struktury danych.
        # Wymagana złożoność czasowa: O(1)

        self.drug_counter = 0 #zliczamy ile jest leków w bazie, zaczynamy od 0, będzie to takze podstawa dla identyfikatora lekow
        self.drugs = {} #przechowuje wszystkie leki w slowniku, zalozenie z zadania ze nie mamy duplikatow uprawnia do korzystania z tego zamiast ze zbiorow   
        self.disease_to_heap = {} #przechowujemy w slowniku jako klucz kolejne objawy/choroby oraz obiekty PQueue zawierajace (skutecznosc, nazwa_leku) sortowane wg zmiennej skutecznosc

    def add_drug(self, drug_name, indications=None, substitutes=None, side_effects=None):
        # Dodaje nowy lek do bazy danych o podanych wskazaniach terapeutycznych, 
        # lekach zastępowanych i efektach ubocznych.
        #
        # Args:
        #   drug_name (str): nazwa leku
        #   indications (list, optional): lista krotek (choroba, skuteczność)
        #   substitutes (list, optional): lista identyfikatorów leków, które mogą być zastąpione przez nowy lek
        #   side_effects (list, optional): lista krotek (objaw, poziom dolegliwości, częstotliwość)
        #
        # Returns:
        #   str: identyfikator dodanego leku
        #
        # Wymagana złożoność czasowa: O(k log K + s + e), gdzie:
        #   - k to liczba wskazań terapeutycznych
        #   - K to maksymalna liczba leków dla dowolnego wskazania terapeutycznego
        #   - s to liczba zamienników
        #   - e to liczba działań niepożądanych
        
        self.drug_counter += 1
        # zwiekszamy licznik lekow w bazie o 1

        drug_id = f"LEK{self.drug_counter:05}" 
        # przydzielamy identyfikator dodawanemu lekowi o postaci "LEKXXXXX", gdzie zapisujemy liczbe z dokladnoscia do 5 cyfr znaczacych 
        # (np. "LEK000001" dla pierwszego leku); jednoczesnie robi sie tu problem gdy baza danych bedzie miala miec wiecej niz 99999 lekow;
        # mozna tez zainicjallizowac inna wartosc cyfr znaczacych aby przewidziec wiecej miejsca na dane, jednak wg informacji ze strony
        # https://rejestry.ezdrowie.gov.pl/rpl/search/public w Polsce zarejestrowanych jest ok. 23 000 produktow leczniczych, zatem za rozsadne
        # uwazam nalozenie ograniczenia na 99999 pozycji w bazie





        risk_score = 0
        worst_side_effect_name = 'Name'
        worst_frequency = 0 #inicjalizuje od 0 zeby pierwsza wartosc na pewno zostala zapisana
        worst_severity = 0
        worst_side_effect = [worst_side_effect_name, worst_frequency, worst_severity]
        #wartosci domyslne dla poszukiwan najintensywniejszego efektu ubocznego oraz risk_score, co bedzie robione w nastepujacej po tym petli
        
        for side_effect in side_effects:  
            #sczytuje kolejne zmienne z listy skutkow ubocznych
            name = side_effect[0]
            severity = side_effect[1]
            frequency = side_effect[2]
            risk_score += severity*frequency

            #porownuje intensywnosc, a jesli intensywnosc jest rowna to czestotliwoscich wystepowania
            if severity>worst_severity:
                worst_side_effect_name = name
                worst_severity = severity
                worst_frequency = frequency
            if severity == worst_severity:
                if frequency > worst_frequency:
                    worst_side_effect_name = name
                    worst_severity = severity
                    worst_frequency = frequency
        #szukam najintensywniejszego efektu ubocznego i zapisze go od razu w slowniku
        #na koncu petli po dodaniu, dzieki czemu funkcja worst_side_effect bedzie dzialala w O(1)
        #tak samo jednoczesnie obliczam dla funkcji risk_score 

        #liczba wskazan terapetucznych o wartosciach conajmniej indeksowana numerem elementu efficacy_counts
        #aby zmiescic sie w odpowiedniej zlozonosci obliczeniowej korzystam z takiej oto listy i petli
        efficacy_counts = [0]*11
        for indication, efficacy in indications:
            for index in range(1, efficacy+1): #dodaje +1 wartosc do kazdego elementu do momentu kiedy nie zrownam sie z konkretna wartoscia efektywnosci
                efficacy_counts[index] += 1
            if indication not in self.disease_to_heap: #jesli nie ma, tworze zarazem kopiec max dla danego wskazania terapeutycznego 
                self.disease_to_heap[indication] = PQueue([])
            self.disease_to_heap[indication].Insert((efficacy, drug_id)) #dodaje wskazanie wraz z lekiem do tego kopca
        #wypelniam takze liste efficacy_counts w ktorej przechowuje liczbe wskazan terapeutycznych
        #o danej efektywnosci dla konkretnego leku, w ten sam sposob dzieki temu bedzie pozniej dzialala
        # funkcja number_of_indications  

        #licznik zastepowanych lekow rowniez bedzie przechowywany jako zmienna w slowniku self.drugs
        for id in substitutes:
            if id in self.drugs:
                self.drugs[id]['alternative_drug_count'] +=1
        #sprawdzam po kolei wszystkie leki ktore dany lek zastepuje i aktualizuje ich wartosci alternative_drug_count
        #wykorzystane to bedzie do funkcji number_of_alternative_drugs


        #dodaje do slownika self.drugs obiekt o kluczu drug_id i o wszystkich wyliczonych tutaj wlasnosciach
        self.drugs[drug_id] = {'name': drug_name, 'indications': indications, 'substitutes': substitutes, 'side_effects': side_effects, 'risk_score' : risk_score, 'worst_side_effect':worst_side_effect_name, 'efficacy_counts': efficacy_counts, 'alternative_drug_count': 0}
        return drug_id

    def number_of_indications(self, drug_id, min_efficacy):
        # Zwraca liczbę wskazań terapeutycznych o efektywności co najmniej min_efficacy dla podanego leku.
        #
        # Args:
        #   drug_id (str): identyfikator leku
        #   min_efficacy (int): minimalna wymagana efektywność
        #
        # Returns:
        #   int: liczba wskazań terapeutycznych spełniających kryterium
        #
        # Wymagana złożoność czasowa: O(1)

        #zasadniczo dla funkcji wszystko sie dzieje w add_drug, tutaj tylko odczytujemy wynik
        return self.drugs[drug_id]['efficacy_counts'][min_efficacy]

    def number_of_alternative_drugs(self, drug_id):
        # Zwraca liczbę leków, które mogą bezpośrednio zastąpić dany lek.
        #
        # Args:
        #   drug_id (str): identyfikator leku
        #
        # Returns:
        #   int: liczba leków mogących zastąpić dany lek
        #
        # Wymagana złożoność czasowa: O(1)


        #zasadniczo dla funkcji wszystko sie dzieje w add_drug, tutaj tylko odczytujemy wynik
        return self.drugs[drug_id]['alternative_drug_count']

    def worst_side_effect(self, drug_id):
        # Zwraca nazwę najbardziej dotkliwego skutku ubocznego dla podanego leku.
        # Najbardziej dotkliwy to skutek o największej częstotliwości spośród tych o największym poziomie dolegliwości.
        #
        # Args:
        #   drug_id (str): identyfikator leku
        #
        # Returns:
        #   str: nazwa najbardziej dotkliwego skutku ubocznego lub None jeśli lek nie ma skutków ubocznych
        #
        # Wymagana złożoność czasowa: O(1)

        #zasadniczo dla funkcji wszystko sie dzieje w add_drug, tutaj tylko odczytujemy wynik
        return self.drugs[drug_id]['worst_side_effect']

    def risk_score(self, drug_id):
        # Zwraca wskaźnik ryzyka (risk score) zdefiniowany jako ważona suma wszystkich działań niepożądanych leku.
        # Risk score = suma(częstość występowania × poziom dolegliwości) po wszystkich efektach ubocznych.
        #
        # Args:
        #   drug_id (str): identyfikator leku
        #
        # Returns:
        #   float: wskaźnik ryzyka
        #
        # Wymagana złożoność czasowa: O(1)

        #zasadniczo dla funkcji wszystko sie dzieje w add_drug, tutaj tylko odczytujemy wynik
        return self.drugs[drug_id]['risk_score']

    def find_best_alternative(self, drug_id, max_steps=2):
        # Zwraca identyfikator leku o minimalnym ryzyku spośród leków, które można zastosować 
        # zamiast leku drug_id przy ograniczeniu liczby zamian (max_steps).
        #
        # Args:
        #   drug_id (str): identyfikator leku
        #   max_steps (int, optional): maksymalna liczba zamian, domyślnie 2
        #
        # Returns:
        #   str: identyfikator leku o minimalnym ryzyku
        #
        # Wymagana złożoność czasowa: funkcja powinna działać istotnie szybciej niż O(D+S)

        #idea: przeszukiwanie wszerz grafu zamiennikow z ograniczeniem na glebokosc poszukiwania
        #tworzymy graf skierowany dla substytutow przegladajac wszystkie id lekow oraz ich zamiennikow (co zczytujemy ze slownika self.drugs)
        #nastepnie za pomoca zmodyfikowanego kodu z wykladu dla poszukiwania BFS przeszukujemy wszerz w poszukiwaniu zamiennika o najnizszym risk_score
        #w odpowiednim momencie go aktualizujac jesli znajdziemy lepszy, jesli nie to wartosci pozostana domyslne 
        
        node_ids = list(self.drugs.keys()) #identyfikatory lekow to wierzcholki
        edges = []
        for source_node_id, data in self.drugs.items():
            for target_node_id in data['substitutes']: #przegladam tylko listy zamiennikow
                edges.append((target_node_id, source_node_id)) #dolaczam kolejne krawedzie w "odwroconej" kolejnosci
        #tworze graf skierowany dla substytutow
        graph = Graph(node_ids, edges, directed= True)

        #tworze liste osiagalnych zamiennikow 
        #sa to id tych lekow
        reachable = graph.BFSFromNode(drug_id, max_steps)
        
        best_candidate = drug_id
        min_risk = self.drugs[drug_id]['risk_score']

        for other_drug in reachable:
            
            if other_drug == drug_id:
                continue
            risk = self.drugs[other_drug]['risk_score']
            if risk<min_risk:
                min_risk = risk
                best_candidate = other_drug
        return best_candidate
    


    def longest_alternative_list(self):
        # Zwraca listę identyfikatorów leków stanowiącą najdłuższy ciąg zamienników leków,
        # gdzie każdy kolejny lek na liście może bezpośrednio zamienić lek poprzedni.
        #
        # Przykład: jeśli A może być zastąpione przez B, B przez C lub D, a C przez D,
        # to wynikiem działania tej funkcji powinna być lista [id(A), id(B), id(C), id(D)].
        #
        # Returns:
        #   list: lista identyfikatorów leków
        #
        # Wymagana złożoność czasowa: O(d), gdzie d to długość zwracanej listy
        
        node_ids = list(self.drugs.keys()) #identyfikatory lekow to wierzcholki
        edges = []
        for source_node_id, data in self.drugs.items():
            for target_node_id in data['substitutes']: #przegladam tylko listy zamiennikow
                edges.append((target_node_id, source_node_id)) #dolaczam kolejne krawedzie w "odwroconej" kolejnosci
        #tworze graf skierowany dla substytutow
        graph = Graph(node_ids, edges, directed= True)

        #idea: szukamy najdluzszej sciezki za pomoca dfs ze spamietywaniem zamiast kolorowania
        #bo operacja czytania ze slownika i tak ma koszt staly
        memoisation = {}
        def dfs(node):
            if node in memoisation: #jesli juz bylismy, to mamy zapisane w slowniku
                return memoisation[node]
            #jesli nie, to inicjalizuje wszystko
            
            max_path = [node] #obecnie najdluzsza sciezka z tego node to sam node
            for neighbor in graph.nodes[node].neighbors: #sprawdzamy sasiadow
                path = dfs(neighbor.id) #przeszukuje wglab
                if len(path) +1 > len(max_path):  #jesli znalazlem dluzsza sciezke to ja dolaczam
                    max_path = [node] + path 
            memoisation[node] = max_path
            return max_path


        longest_path = [] #sprawdzam najdlusza sciezke dla kazdego wierzcholka
        for node_id in node_ids:
            path = dfs(node_id)
            if len(path)>len(longest_path):
                longest_path = path

        return longest_path
    
    
    def find_best_drug_for_indication(self, disease_name):
        # Zwraca identyfikator leku o największej efektywności dla wskazanej choroby.
        # W przypadku wielu leków o takiej samej efektywności, zwraca najpóźniej dodany do bazy.
        #
        # Args:
        #   disease_name (str): nazwa choroby
        #
        # Returns:
        #   str: identyfikator leku o największej efektywności
        #
        # Wymagana złożoność czasowa: O(1)

        #zasadniczo dla funkcji wszystko sie dzieje w add_drug, tutaj tylko odczytujemy wynik
        #pamietamy ze w slowniku disease_to_heap trzymamy kopiec typu max z elementami (efficacy, drug_id), zatem wystarczy wyciagnac gorny element kopca
        #zeby znalezc najlepszy lek na dana dolegliwosc

        if disease_name not in self.disease_to_heap: #zabezpieczenie zeby nie odczytac wartosci ktorej nie ma
            return ""
        return self.disease_to_heap[disease_name].FindMax()[1]  


    def update_best_indication(self, disease_name, new_efficacy):
        # Zmienia efektywność najlepszego leku dla wskazanej choroby, tj.
        # leku, który jest wynikiem działania find_best_drug_for_indication
        #
        # Args:
        #   disease_name (str): nazwa choroby
        #   new_efficacy (int): nowa efektywność
        #
        # Wymagana złożoność czasowa: O(log K)


        heap = self.disease_to_heap[disease_name]
        old_efficacy, name = heap.ExtractMax()
        #znajdujemy lek o najlepszej skutecznosci wyciagajac go z kopca
        
        indications = self.drugs[name]['indications']
        for i in range(len(indications)): 
            if indications[i][0] == disease_name:
                indications[i] = (disease_name, new_efficacy)
                break
        #aktualizacja danych w indications

        eff_counts = self.drugs[name]["efficacy_counts"]
        for i in range(old_efficacy+1, new_efficacy+1):
            eff_counts[i] += 1
        #aktualizacja danych w efficacy_counts

        heap.Insert((new_efficacy, name))
        #zwracamy go z powrotem do kopca



#DODATKOWE ALE POTRZEBNE

#kopia kodu z wykladu
#kopiec binarny w reprezentacji tablicowej
def Parent(i):
   return i//2   

def Left(i):
   return i*2   

def Right(i):
   return i*2+1
    
class PQueue:
    def UpHeap(self, i):
       while i>1 and self.heap[i]>self.heap[Parent(i)]:
          self.heap[i],self.heap[Parent(i)] = self.heap[Parent(i)],self.heap[i]
          i = Parent(i)
    def DownHeap(self, i):
       while True:
          MaxEl = i
          for j in (Left(i), Right(i)):
             if j<len(self.heap) and self.heap[j]>self.heap[MaxEl]:
                MaxEl = j
          if MaxEl!=i:
             self.heap[i],self.heap[MaxEl] = self.heap[MaxEl],self.heap[i]
             i = MaxEl
          else: break
    def __init__(self, L):
       self.heap = [None] # właściwe elementy kopca znajdą się na self.heap[1:]
       self.heap.extend(L) # L nie musi być listą, może być dowolnym iteratorem
       r = len(self.heap)//2
       for i in range(r, 0, -1):
          self.DownHeap(i)
    def Insert(self, x):
       self.heap.append(x)
       self.UpHeap(len(self.heap)-1)
    def Increase(self, i, x):
       self.heap[i] = x
       self.UpHeap(i)
    def FindMax(self):
       return self.heap[1]
    def ReplaceMax(self, x):
       x,self.heap[1] = self.heap[1],x
       self.DownHeap(1)
       return x
    def ExtractMax(self):
       x = self.heap.pop()
       if len(self.heap)>1:
          return self.ReplaceMax(x)
       else:
          return x
       
#implementacja grafow z wykladu
#potrzebny bedzie BFS, lekko jednak zmodyfikowany o maksymalna glebokosc poszukiwan 
class BackEdgeError(Exception):
    pass

class GraphNode:
    def __init__(self, node_id):
        self.id = node_id
        self.neighbors = []
    def AddNeighbor(self, neighbor):
        self.neighbors.append(neighbor)

    def DFS(self, color):
        color[self.id] = "grey"
        for node in self.neighbors:
            if color[node.id]=="white":
                node.DFS(color)
        color[self.id] = "black"

class Graph:
    def __init__(self, node_ids, edges, directed=True):
       self.nodes = {nid: GraphNode(nid) for nid in node_ids}
       if directed:
           edges_rev = []
       else:
           edges_rev = [(trg, src) for (src, trg) in edges]
       for source, target in edges + edges_rev:
           self.nodes[source].AddNeighbor(self.nodes[target])
    def PrintEdges(self):
        for sid, snode in self.nodes.items():
            for tnode in snode.neighbors:
                print(sid, "->", tnode.id)
    def BFSFromNode(self, source, max_steps): 
        #implementacja z wykladu zmodyfikowana o max_steps
        #podobniez fragmenty kodu z wykladu gdzie uzywano klasy Queue() zastapiano 
        #pythonowa implementacja w postaci collections.deque, zamieniono tez odpowiednie metody, te zmiany oznaczono #deque
        #fragmenty funkcji odpowiadajace za zatrzymanie poszukiwan po osiagnieciu max_steps oznaczono #MODYFIKACJA

        from collections import deque
        distance = {nid: float('inf') for nid in self.nodes}  #MODYFIKACJA
        distance[source] = 0 #MODYFIKACJA
        result =[] #MODYFIKACJA
        
        color = {nid: "white" for nid in self.nodes}
        todo = deque() #deque
        color[source] = "grey"
        todo.append(source) #deque
        
        while todo: #deque
            current = todo.popleft() #deque
            
            dist = distance[current] #MODYFIKACJA
            if dist<=max_steps: #MODYFIKACJA
                result.append(current) #MODYFIKACJA
            if dist > max_steps: #MODYFIKACJA
                continue #MODYFIKACJA

            for node in self.nodes[current].neighbors:
                if color[node.id]=="white":
                    color[node.id] = "grey"
                    distance[node.id] = dist +1 #MODYFIKACJA
                    todo.append(node.id) #deque
            color[current] = "black"

        return result #bedzie to lista id lekow osiagalnych przy danym max_steps
    

