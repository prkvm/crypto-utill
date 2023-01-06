from PyQt5 import QtWidgets, QtGui, QtCore
from PyQt5.QtWidgets import QInputDialog, QMessageBox, QFileDialog, QTableWidget
from bs4 import BeautifulSoup
import create_db
import requests
import os
from ui_py_forms import mainui, historyui


class MainWindow(QtWidgets.QMainWindow, mainui.Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.initUi()
        with open('crypto_names', 'r', encoding='utf-8') as infile:
            self.crypto_names = infile.readlines()
            self.crypto_names.sort()
        self.current_crypto = ''

    def initUi(self):
        self.setupUi(self)
        self.add_favoutites_on_startup()
        self.setWindowIcon(QtGui.QIcon('btc_logo.png'))
        self.setWindowTitle("Программа для взаимодействия с криптовалютой")
        self.Price_Button.clicked.connect(self.calculate)
        self.Add_Favourite_Button.clicked.connect(self.add_to_favourites)
        self.Favourite_List.itemClicked.connect(self.get_name_from_favoutites)
        self.Delete_Favourite_Button.clicked.connect(self.del_name_from_favourites)
        self.History_Button.clicked.connect(self.open_history)

    def get_crypto_price(self, name):
        if not name:
            self.show_error("Вы не написали или не выбрали криптовалюту")
            return ''
        url = 'https://www.google.com/search?q=' + name + '+price'

        HTML = requests.get(url)

        soup = BeautifulSoup(HTML.text, 'html.parser')

        text = soup.find('div', attrs={'class': 'BNeawe iBp4i AP7Wnd'}).find('div',
                                                                             attrs={
                                                                                 'class': 'BNeawe iBp4i AP7Wnd'}).text
        return text

    def calculate(self):
        try:
            name = self.Crypto_Name_Input_LineEdit.text()
            price = self.get_crypto_price(name)
            self.Crypto_Price_Output_LineEdit.setText(price)
            database.add_info_to_history(name, price)
        except AttributeError:
            self.show_error("Такой криптовалюты не существует")
        except Exception:
            self.show_error("Что-то пошло не так")

    def add_to_favourites(self):
        coin_name, ok = QInputDialog.getText(self, "Добавить монету", "Название монеты: ")
        if ok and coin_name:
            database.add_to_favourite_list(coin_name)
            self.Favourite_List.addItem(coin_name)

    def add_favoutites_on_startup(self):
        for coin in database.get_coins_from_bd():
            self.Favourite_List.addItem(coin[0])

    def get_name_from_favoutites(self):
        name = self.Favourite_List.selectedItems()[0].text()
        self.Crypto_Name_Input_LineEdit.clear()
        self.Crypto_Name_Input_LineEdit.setText(name)

    def del_name_from_favourites(self):
        if self.Favourite_List.selectedItems():
            name = self.Favourite_List.selectedItems()[0].text()
            database.delete_from_favourite_list(name)
            self.Favourite_List.clear()
            for coin in database.get_coins_from_bd():
                self.Favourite_List.addItem(coin[0])
            self.Crypto_Name_Input_LineEdit.clear()
            self.Crypto_Price_Output_LineEdit.clear()

    def show_error(self, text):
        msgBox = QMessageBox()
        msgBox.setWindowTitle("Ошибка!")
        msgBox.setText(text)
        msgBox.exec_()

    def binary_search_for_matching_string(self, key, values):
        lo = 0
        hi = len(values) - 1
        while lo <= hi:
            mid = lo + (hi - lo) // 2
            if values[mid].startswith(key):
                return values[mid]
            elif values[mid] < key:
                lo = mid + 1
            else:
                hi = mid - 1
        return None

    def get_crypt(self, crypto_name):
        crypto = self.binary_search_for_matching_string(crypto_name, self.crypto_names)
        if crypto is None:
            self.Crypto_Name_Input_LineEdit.setText("No match")
        else:
            self.Crypto_Name_Input_LineEdit.setText(crypto)

    def do_backspace(self):
        if self.current_crypto:
            self.current_crypto = self.current_crypto[:-1]
        self.get_crypt(self.current_crypto)

    def click(self, key):
        self.current_crypto = self.current_crypto + key
        self.get_crypt(self.current_crypto)

    def keyPressEvent(self, event):
        if event.type() == QtCore.QEvent.KeyPress:
            if event.key() == 16777219:
                self.do_backspace()
            else:
                self.click(event.text())

    def open_history(self):
        self.history = HistoryWindow()
        self.history.show()


class HistoryWindow(QtWidgets.QMainWindow, historyui.Ui_HistoryWindow):
    def __init__(self):
        super().__init__()
        self.initUi()

    def initUi(self):
        self.setupUi(self)
        self.loadData()
        self.History_DB_TableWidget.itemChanged.connect(self.item_changed)
        self.Save_Button.clicked.connect(self.saveChanges)
        self.Load_Button.clicked.connect(self.loadData)
        self.Search_Note_By_Word.clicked.connect(self.findNote)
        self.setWindowIcon(QtGui.QIcon('btc_logo.png'))
        self.setWindowTitle("История запросов")
        self.modified = {}

    def loadData(self):
        self.History_DB_TableWidget.setRowCount(0)
        result = database.selectALL()
        for row_number, row_data in enumerate(result):
            self.History_DB_TableWidget.insertRow(row_number)
            for column_number, data in enumerate(row_data):
                self.History_DB_TableWidget.setItem(row_number, column_number, QtWidgets.QTableWidgetItem(str(data)))

    def item_changed(self, item):
        self.modified[item.row() + 1] = item.text()

    def saveChanges(self):
        if self.modified:
            database.saveChangedHistory(self.modified)
            self.modified.clear()

    def findNote(self):
        if self.Search_Notes_LineEdit:
            result = database.findNoteByWord(self.Search_Notes_LineEdit.text())
            self.History_DB_TableWidget.setRowCount(0)
            for row_number, row_data in enumerate(result):
                self.History_DB_TableWidget.insertRow(row_number)
                for column_number, data in enumerate(row_data):
                    self.History_DB_TableWidget.setItem(row_number, column_number,
                                                        QtWidgets.QTableWidgetItem(str(data)))


if __name__ == "__main__":
    with open("crypto_names", 'w', encoding="utf-8") as f:
        f.write("bitcoin \nbitcoin \nethereum \nethereum \ntether \ntether \nusd coin \nusd coin \nbinance usd"
                " \nbinance usd \nxrp \nxrp \ndogecoin \ndogecoin"
                " \ncardano \ncardano \ntron \ntron \nlitecoin \nlitecoin \nethereum classic"
                " \nethereum classic \nstellar \nstellar \nmonero"
                " \nmonero \neos \neos \ndash \ndash \ntether \ntether \nbitcoin cash"
                " \nbitcoin cash \nusdt \nusdt \nzilliqa \nzilliqa")
        f.close()
    if "crypto_history.sqlite" not in os.listdir(os.getcwd()):
        database = create_db.DataBase()
        database.create()
    else:
        database = create_db.DataBase()
    app = QtWidgets.QApplication([])
    window = MainWindow()
    window.show()
    app.exec_()
