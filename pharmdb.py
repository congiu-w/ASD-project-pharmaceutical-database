# Duży projekt zaliczeniowy z ASD 2025
# PharmDB – system zarządzania i analizy leków
from collections import deque

class PharmDB:
    # Klasa przechowująca kompleksową bazę danych leków oraz umożliwiająca analizę ich wzajemnych zależności.
    # System zapewnia efektywne odpowiedzi na zapytania dotyczące bezpieczeństwa przyjmowanych leków 
    # i optymalizacji ich doboru.
    #
    # Kazdy lek jest opisany następującymi atrybutami:
    # - id: unikalny identyfikator nadawany przez system 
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
        self.graph = Graph() #graf zamiennikow 
        self.longest_len_to = {} #slownik do przechowywania najdluzszej listy lekow ktore prowadza do niego (programowanie dynamiczne), kluczem jest identyfikator leku, a wartoscia najdluzsza sciezka lekow prowadzaca do niego
        self.longest_prev = {} #slownik przechowujacy te najdluzsze sciezki, kluczem jest identyfikator leku, a wartoscia poprzedni lek w najdluzszej sciezce do niego prowadzacej
        self.longest_end = None #identyfikator ostatniego leku w najdluzszej sciezce do niego prowadzacej 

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
        drug_id = f"LEK{self.drug_counter}" 
        drug_order = self.drug_counter #liczba porzadkowa odpowiadajaca kolejnosci dodania do bazy danych

        risk_score = 0.0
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
        indications_dict = {}
        efficacy_counts = [0]*11
        for indication, efficacy in indications:
            indications_dict[indication] = efficacy #bede przechowywac w slowniku
            for index in range(1, efficacy+1): #dodaje +1 wartosc do kazdego elementu do momentu kiedy nie zrownam sie z konkretna wartoscia efektywnosci
                efficacy_counts[index] += 1
            if indication not in self.disease_to_heap: #jesli nie ma, tworze zarazem kopiec max dla danego wskazania terapeutycznego 
                self.disease_to_heap[indication] = PQueue([])
            self.disease_to_heap[indication].Insert((efficacy, drug_id)) #dodaje wskazanie wraz z lekiem do tego kopca
        #wypelniam takze liste efficacy_counts w ktorej przechowuje liczbe wskazan terapeutycznych
        #o danej efektywnosci dla konkretnego leku, w ten sam sposob dzieki temu bedzie pozniej dzialala
        # funkcja number_of_indications  

        #do grafu zamiennikow dodaje dodawany lek jako wierzcholek oraz tworze krawedzie miedzy nim a jego zamiennikami
        self.graph.add_vertex(drug_id)
        for substitute_id in substitutes:
            self.graph.add_edge(substitute_id, drug_id)
            #self.graph.add_edge(drug_id, substitute_id)
            if substitute_id in self.drugs:
                self.drugs[substitute_id]['alternative_drug_count'] += 1
                        #licznik zastepowanych lekow rowniez bedzie przechowywany jako zmienna w slowniku self.drugs
                        #sprawdzam po kolei wszystkie leki ktore dany lek zastepuje i aktualizuje ich wartosci alternative_drug_count
                        #wykorzystane to bedzie do funkcji number_of_alternative_drugs

        #za pomoca programowanie dynamicznego szukamy najdluzszej listy zamiennikow dla tego konkretnego leku
        #inicjalizujemy lancuch z samym jednym lekiem
        best_length = 1
        best_previous = None
        #iterujemy po wszystkich jego zamiennikach
        for substitute in substitutes:
            #sprawdzamy czy dla tego zamiennika mamy juz obliczona dlugosc lancucha, jesli tak to dodajemy do obecnie badanego
            if substitute in self.longest_len_to:
                candidate = self.longest_len_to[substitute] + 1
                #jesli to lepsze niz najlepsza obecnie dlugosc to aktualizujemy najlepsza dlugosc
                if candidate > best_length:
                    best_length = candidate
                    best_previous = substitute
        #zapisujemy w slownikach jako bazach do przechowywania elementow programowania dynamicznego
        self.longest_len_to[drug_id] = best_length
        self.longest_prev[drug_id] = best_previous
        #aktualizujemy wskaznik najdluzszego lancucha zamiennikow lekow
        if self.longest_end is None or best_length >self.longest_len_to[self.longest_end]:
            self.longest_end = drug_id

        #dodaje do slownika self.drugs obiekt o kluczu drug_id i o wszystkich wyliczonych tutaj wlasnosciach
        self.drugs[drug_id] = {'name': drug_name, 'indications': indications_dict, 'substitutes': substitutes, 'side_effects': side_effects, 'risk_score' : risk_score, 'worst_side_effect':worst_side_effect_name, 'efficacy_counts': efficacy_counts, 'alternative_drug_count': 0, 'drug_order' : drug_order}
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

        #idea: standardowe BFS z ograniczeniem na maksymalna odleglosc 
        
        best_id = drug_id
        best_risk = self.drugs[drug_id]['risk_score']

        queue = deque([(drug_id, 0)])
        visited = {drug_id}
        while queue:
            node, distance = queue.popleft()
            #przerywamy jesli osiagnelismy maksymalna odleglosc
            if distance > max_steps:
                continue
            #sprawdzamy kandydata na najlepszy zamiennik
            if node != drug_id:
                risk = self.drugs[node]['risk_score']
                #jesli jest lepszy to zamieniamy
                if risk < best_risk:
                    best_risk = risk
                    best_id = node

            if distance <= max_steps:
                #jesli nie osiagnelismy maksymalnego dystansu to do kolejki dodajemy wszystkich bezposrednich zamiennikow ktorych jeszcze nie odwiedzilismy
                #dodajemy ich do kolejki z dystansem +1
                for neighbour in self.graph.neighbours(node):
                    if neighbour not in visited:
                        visited.add(neighbour)
                        queue.append((neighbour, distance+1))
        return best_id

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
        # idea: odtwarzamy najdluzsza trase z programowania dynamicznego, zaczynamy od globalnego wskaznika leku ktory jest na koncu najdluzszej listy 
        # nastepnie dodajemy go do listy, odczytujemy jego najdluzsza liste poprzednikow ze slownika i cofamy sie iteracyjnie dalej
        # na koncu odwracamy te liste
        if self.longest_end is None:
            return []
        path = []
        current = self.longest_end
        while current is not None:
            path.append(current)
            current = self.longest_prev[current]
        path.reverse()
        return path
        

    
    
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

        if disease_name not in self.disease_to_heap or not self.disease_to_heap.get(disease_name): #zabezpieczenie zeby nie odczytac wartosci ktorej nie ma
            return ""
        top = self.disease_to_heap.get(disease_name).FindMax()
        return top[1] 


    def update_best_indication(self, disease_name, new_efficacy):
        # Zmienia efektywność najlepszego leku dla wskazanej choroby, tj.
        # leku, który jest wynikiem działania find_best_drug_for_indication
        #
        # Args:
        #   disease_name (str): nazwa choroby
        #   new_efficacy (int): nowa efektywność
        #
        # Wymagana złożoność czasowa: O(log K)

        #korzystamy z kopcow ktore opisalismy w funkcji add_drug oraz zainicjowalismy w __init__, na samej gorze kopca znajduje sie najlepszy lek
        #stad tez wyciagamy go, zmieniamy jego skutecznosc oraz w petli liczbe wskazan terapeutycznych do konkretnej skutecznosci (rozpatrujemy przypadki gdy skutecznosc sie zmienia w gore oraz w dol)
        #nastepnie z nowa skutecznoscia umieszczamy ponownie lek w kopcu
        heap = self.disease_to_heap[disease_name]
        top = heap.ExtractMax()
        if top is None:
            return
        old_efficacy, drug_id = top

        self.drugs[drug_id]['indications'][disease_name] = new_efficacy

        efficacy_counts = self.drugs[drug_id]['efficacy_counts']
        if new_efficacy>old_efficacy:
            for i in range(old_efficacy+1, new_efficacy+1):
                efficacy_counts[i]+=1
        elif new_efficacy<old_efficacy:
            for i in range(new_efficacy+1, old_efficacy+1):
                efficacy_counts[i] -= 1

        heap.Insert((new_efficacy, drug_id))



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
       
#implementacja grafow wykorzystujaca slowniki, osobno dodajemy do grafu krawedzie oraz wierzcholki
#rozszerzamy o funkcje zwrajaca sasiadujace wierzcholki
#graf jest skierowany (tworzymy krawedz (u,v) w funkcji add_edge)
#wykorzystamy ja do przechowywania zamiennikow
class Graph:
    def __init__(self):
       self.adj = {}
    def add_vertex(self, v):
        if v not in self.adj: 
            self.adj[v] = []
    def add_edge(self, u, v):
        if u not in self.adj: 
            self.adj[u] = []
        if v not in self.adj: 
            self.adj[v] = []
        self.adj[u].append(v)
    def neighbours(self, u):
        return self.adj.get(u, [])