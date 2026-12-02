import sys
import os
import subprocess
from datetime import datetime
from rdc_tarantool import *
from PyQt5 import QtWidgets
from PyQt5.QtCore import QProcess, QByteArray
os.environ.pop("GTK_PATH", None)
os.environ.pop("GIO_MODULE_DIR", None)

if sys.platform.startswith("linux"):
    os.environ["QT_QPA_PLATFORM"] = "xcb"



class MyWin(QtWidgets.QMainWindow):
    count = 0
    selected_text = ""
    device = ""
    def __init__(self, parent = None):
        QtWidgets.QWidget.__init__(self, parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.actionExit_2.triggered.connect(self.exit_func)
        self.ui.pushButton.clicked.connect(self.show_devices_func)
        self.ui.listWidget.itemClicked.connect(self.item_select_func)
        self.ui.pushButton_start.clicked.connect(self.make_iso_func)
        self.ui.pushButton_exit.clicked.connect(self.exit_func)
        self.ui.pushButton_umount.clicked.connect(self.umount_device_func)
        self.ui.pushButton_start.setEnabled(False)

   
    def show_devices_func(self):
        self.ui.listWidget.clear()
        show_dev = subprocess.run(["lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINTS"], capture_output=True, text=True)        
        lst_devs = show_dev.stdout.splitlines()
        for dv in lst_devs:
            self.ui.listWidget.addItem(dv)

       
    def item_select_func(self, item):
        self.device = ""
        self.selected_text = item.text()
        dev_txt = self.selected_text
        res = dev_txt.split(" ")
        raw_str = res[0]
        for i in raw_str:
            if i.isalnum():
                self.device += i
        # print(self.device)
        self.ui.label1.setText("Attention!")
        self.ui.label2.setText("The device must be unmounted before an image is created.")
        self.ui.pushButton_umount.setStyleSheet("background-color: rgb(241, 111, 111); border: 2px solid rgb(192, 28, 40); border-radius: 7px; color: white;")       
        

    
    def make_iso_func(self):
        self.process = QProcess(self)
        self.process.finished.connect(self.on_dd_finished)
        self.process.readyReadStandardError.connect(self.on_dd_progress)
        program = 'sudo'
        arguments = [
            'dd',
            f'if=/dev/{self.device}',
            f'of={self.device}_image.iso',
            'status=progress'
        ]
        self.ui.statusbar.clearMessage()
        self.ui.statusbar.showMessage("Copy in progress!")
        self.process.start(program, arguments)
        print('rdc is started in background')


    def on_dd_progress(self):
        raw_data = self.process.readAllStandardError().data()
        text = raw_data.decode('utf-8', errors='ignore')
        lines = text.replace('\r', '\n').strip().split('\n')
        if lines:
            last_line = lines[-1]
            self.ui.statusbar.showMessage(f"Progress: {last_line}")
        else:
            self.ui.statusbar.showMessage(f"Progress is OK!")

        

    def on_dd_finished(self, exit_code, exit_status):
        print(f"rdc is fiinished {exit_code}")
        self.on_dd_progress()
        stdout = self.process.readAllStandardOutput().data().decode()
        stderr = self.process.readAllStandardError().data().decode('utf-8', errors='ignore')

        if exit_code == 0:
            print(f"programm is OK: {stdout}")
        else:
            print(f"rdc is ERR: {stderr}")


    def umount_device_func(self):
        self.process = QProcess(self)
        program = 'sudo'
        arguments = [
            'umount',
            f'/dev/{self.device}'
        ]
        self.process.start(program, arguments)
        self.ui.pushButton_start.setEnabled(True)
        self.ui.pushButton_start.setStyleSheet("background-color: rgb(143, 240, 164);")
        self.ui.pushButton_umount.setStyleSheet("background-color: none;")
        

   
    def exit_func(self):
        exit()




if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    myapp = MyWin()
    myapp.show()
    sys.exit(app.exec_())