import sys,json
from pathlib import Path
from datetime import date
import pandas as pd
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt,QDate,QLocale,QTranslator,QLibraryInfo
from matplotlib import rcParams, font_manager
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from database import Database,CATEGORIES
from analysis import *
from demo import seed
from theme import apply_theme

TRANSLATIONS = {'Expense': '支出', 'Income': '收入', 'Food': '餐飲', 'Transport': '交通', 'Shopping': '購物', 'Entertainment': '娛樂', 'Housing': '住宿', 'Education': '教育', 'Other': '其他', 'Allowance': '生活費', 'Salary': '薪資', 'All': '全部', 'Synthetic': '合成資料', 'snapshot': '分析快照', 'id': '編號', 'date': '日期', 'type': '類型', 'category': '分類', 'amount': '金額', 'notes': '備註', 'Category': '分類', 'Budget': '預算', 'Used': '已使用', 'Remaining': '剩餘', 'Status': '狀態', 'Method': '方法', 'Month-end NT$': '月底預測 NT$', 'Historical average': '歷史平均', 'Moving average (7 days)': '移動平均（7天）', 'Linear regression': '線性迴歸', 'Precision': '精確率', 'Recall': '召回率', 'N': '樣本數', 'Silhouette': '輪廓係數', 'Month': '月份', 'Cluster': '群組', 'Strategy': '策略', 'Fixed daily': '固定每日', 'Category based': '分類預算', 'Adaptive': '自適應', 'Spent': '支出', 'Ending balance': '期末餘額', 'Days constrained': '受限天數', 'Deferred demand': '延後消費需求', 'name': '名稱', 'target': '目標金額', 'saved': '已儲蓄', 'created': '建立時間', 'kind': '類型', 'True': '是', 'False': '否', 'Invalid transaction': '交易資料無效'}
REVERSE = {TRANSLATIONS[k]:k for k in CATEGORIES + ["All", "Allowance", "Salary"]}
def tr(value):
    return TRANSLATIONS.get(str(value), str(value))

class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('學生智慧財務分析系統'); self.resize(1200,800)
        root=Path.home()/'.student_finance';root.mkdir(exist_ok=True);self.root=root;self.demo=False;self.db=Database(root/'personal.sqlite')
        self.resize(1440,900);self.setMinimumSize(950,650)
        shell=QWidget();self.setCentralWidget(shell);outer=QHBoxLayout(shell);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0)
        side=QWidget();side.setObjectName('sidebar');side.setFixedWidth(220);outer.addWidget(side)
        sl=QVBoxLayout(side);sl.setContentsMargins(14,25,14,20)
        brand=QLabel('智慧財務');brand.setObjectName('brand');sl.addWidget(brand)
        sub=QLabel('學生版 / 新台幣');sub.setObjectName('subbrand');sl.addWidget(sub);sl.addSpacing(24)
        self.nav=QListWidget();self.nav.setObjectName('navigation');sl.addWidget(self.nav)
        self.mode=QLabel('個人帳本');self.mode.setObjectName('subbrand');sl.addWidget(self.mode)
        w=QWidget();w.setObjectName('workspace');outer.addWidget(w,1);self.layout=QVBoxLayout(w);self.layout.setContentsMargins(26,22,26,22);self.layout.setSpacing(16)
        top=QHBoxLayout();self.layout.addLayout(top);self.title=QLabel('財務總覽');self.title.setObjectName('heading');top.addWidget(self.title);top.addStretch()
        self.month=QDateEdit(QDate.currentDate());self.month.setDisplayFormat('yyyy-MM');self.month.setCalendarPopup(True);top.addWidget(self.month);self.month.dateChanged.connect(self.refresh)
        self.button(top,'個人／展示',self.switch);self.button(top,'匯出 CSV',self.export);self.button(top,'＋ 新增交易',lambda:self.edit())
        self.tabs=QStackedWidget();self.layout.addWidget(self.tabs,1);self.nav.currentRowChanged.connect(self.navigate);self.refresh()
    def navigate(self,index):
        if 0<=index<self.tabs.count():
            self.tabs.setCurrentIndex(index);self.title.setText(self.nav.item(index).text())
    def metrics(self,l,income,total):
        row=QHBoxLayout();l.addLayout(row)
        for label,value,color in [('本月收入',income,'#168578'),('本月支出',total,'#b45353'),('本月結餘',income-total,'#24364b')]:
            card=QFrame();card.setObjectName('metric');cl=QVBoxLayout(card);cl.setContentsMargins(20,16,20,16)
            a=QLabel(label);a.setObjectName('metricLabel');cl.addWidget(a)
            v=QLabel(f'NT$ {value:,}');v.setObjectName('metricValue');v.setStyleSheet('color:'+color);cl.addWidget(v);row.addWidget(card)
    def button(self,l,text,fn):
        b=QPushButton(text);l.addWidget(b);b.clicked.connect(fn);return b
    def switch(self):
        self.db.conn.close();self.demo=not self.demo;self.db=Database(self.root/('demo.sqlite' if self.demo else 'personal.sqlite'))
        if self.demo and self.db.frame().empty:seed(self.db)
        self.mode.setText('合成展示帳本' if self.demo else '個人帳本');self.refresh()
    def export(self):
        p,_=QFileDialog.getSaveFileName(self,'匯出交易','transactions.csv','CSV (*.csv)',options=QFileDialog.Option.DontUseNativeDialog)
        if p:self.db.frame().to_csv(p,index=False,encoding='utf-8-sig')
    def table(self,l,df):
        t=QTableWidget(len(df),len(df.columns));t.setAlternatingRowColors(True);t.verticalHeader().setVisible(False);t.verticalHeader().setDefaultSectionSize(36);t.setHorizontalHeaderLabels([tr(c) for c in df.columns]);t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers);t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        for i,row in enumerate(df.itertuples(index=False,name=None)):
            for j,v in enumerate(row):t.setItem(i,j,QTableWidgetItem(f'{v:,.2f}' if isinstance(v,float) else tr(v) if df.columns[j] not in ('name','notes') else (tr(v) if df.columns[j]=='notes' and v=='Synthetic' else str(v))))
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        # Show up to eight rows before using the table's own scrollbar.
        t.setMinimumHeight(52 + 36 * max(2, min(len(df), 8)))
        l.addWidget(t)
        return t
    def page(self,name):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(0, 0, 8, 8)
        l.setSpacing(12)
        l.setAlignment(Qt.AlignmentFlag.AlignTop)
        l.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        scroll.setWidget(w)
        self.tabs.addWidget(scroll)
        self.nav.addItem(name)
        return l
    def label(self,l,s):
        a=QLabel(s);a.setWordWrap(True);l.addWidget(a)
    def refresh(self,*args):
        if not hasattr(self,'tabs'):return
        self.nav.blockSignals(True);idx=max(0,self.tabs.currentIndex());self.nav.clear()
        while self.tabs.count():
            old=self.tabs.widget(0);self.tabs.removeWidget(old);old.deleteLater()
        self.m=self.month.date().toString('yyyy-MM');df=self.db.frame();x=df[df.date.str.startswith(self.m)] if not df.empty else df; e=expenses(x); total=e.amount.sum(); income=x[x.type=='Income'].amount.sum()
        l=self.page('財務總覽');self.metrics(l,income,total)
        limits=self.db.frame('SELECT amount FROM budgets WHERE month=? AND category=?',(self.m,'All'))
        if not limits.empty:
            limit=int(limits.amount.iloc[0]);self.label(l,f'每月預算：NT$ {limit:,} ｜ 剩餘：NT$ {limit-total:,}')
            progress=QProgressBar();progress.setValue(min(100,int(total/limit*100)));progress.setFormat(f'{total/limit*100:.0f}% 已使用');l.addWidget(progress)
        else:self.label(l,'請至預算管理設定每月預算。')
        fig=Figure(figsize=(9,5),layout='constrained');a,b=fig.subplots(1,2);g=e.groupby('category').amount.sum()
        if len(g):a.pie(g,labels=[tr(c) for c in g.index],autopct='%1.0f%%',pctdistance=.79,wedgeprops={'width':.42,'edgecolor':'white'})
        else:a.text(.5,.5,'尚無支出',ha='center')
        a.set_title('支出分類');d=daily(df,self.m);b.plot(range(1,len(d)+1),d.cumsum(),color="#168578",linewidth=2.5);b.grid(alpha=.2);b.set_title('每日累積支出');b.set_xlabel('日期');canvas=FigureCanvasQTAgg(fig);canvas.setMinimumHeight(320);l.addWidget(canvas);week=pd.to_datetime(e.date).dt.dayofweek;self.label(l,f'平日總支出：{e[week<5].amount.sum():,} ｜ 假日總支出：{e[week>=5].amount.sum():,}')
        self.label(l,'近期交易');self.table(l,x[['date','type','category','amount','notes']].sort_values('date',ascending=False).head(5))
        l=self.page('收支紀錄')
        bar=QHBoxLayout();l.addLayout(bar)
        search=QLineEdit();search.setPlaceholderText('搜尋分類、備註、日期或類型');bar.addWidget(search)
        transactions=self.table(l,x[['id','date','type','category','amount','notes']].sort_values('date',ascending=False))
        transactions.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        search.textChanged.connect(lambda text, table=transactions:self.filter_transactions(table,text))
        self.button(bar,'新增',lambda:self.edit())
        self.button(bar,'編輯',lambda checked=False, table=transactions:self.edit_selected_transaction(table))
        self.button(bar,'刪除',lambda checked=False, table=transactions:self.delete(table))
        l=self.page('預算管理');bar=QHBoxLayout();l.addLayout(bar);self.button(bar,'設定預算',self.budget);bt=self.db.frame('SELECT category,amount FROM budgets WHERE month=?',(self.m,));rows=[]
        for r in bt.itertuples():
            used=total if r.category=='All' else e[e.category==r.category].amount.sum();rows.append([r.category,r.amount,used,r.amount-used,'超出預算' if used>r.amount else '預算內'])
        t=self.table(l,pd.DataFrame(rows,columns=['Category','Budget','Used','Remaining','Status']));self.button(bar,'刪除預算',lambda checked=False, table=t:self.remove_budget(table));
        for r in rows:
            if r[2]>r[1]:self.label(l,f'{tr(r[0])}：超出預算 NT$ {r[2]-r[1]:,}，請檢視支出。')
            elif r[2]>=.8*r[1]:self.label(l,f'{tr(r[0])} 已使用至少 80% 的預算。')
            p=QProgressBar();p.setValue(min(100,int(r[2]/r[1]*100)));p.setFormat(f'{tr(r[0])}：{r[2]/r[1]*100:.0f}%');l.addWidget(p)
        l=self.page('支出預測');p=pd.Period(self.m,'M');today=pd.Timestamp(date.today());cut=min(today,p.end_time.normalize());pred={}
        if cut>=p.start_time and not df.empty:
            prior=df[df.date<p.start_time.strftime('%Y-%m-%d')];hist=[]
            if not prior.empty:
                for m in pd.period_range(prior.date.min()[:7],p-1,freq='M'):hist.extend(daily(prior,str(m)))
            obs=daily(df,self.m).iloc[:(cut-p.start_time).days+1];pred=forecast(hist,obs,p.days_in_month) if len(prior) or len(e) else {}
        self.label(l,'預測僅使用截至選定日期的紀錄。無紀錄日期視為零支出；歷史月份顯示實際總額。');self.table(l,pd.DataFrame(list(pred.items()),columns=['Method','Month-end NT$']));self.label(l,'歷史滾動回測：以每月15日為截點，排除首月與最新月份。');self.table(l,evaluate_forecast(df));
        if pred and not bt[bt.category=='All'].empty:
            limit=bt[bt.category=='All'].amount.iloc[0];self.label(l,'預算警告：至少一種預測超過每月預算。' if max(pred.values())>limit else '所有預測皆在每月預算內。')
        l=self.page('異常消費');self.label(l,'異常僅供檢視，不代表浪費。各分類至少需要8筆先前交易。');an=anomalies(df);flags=an[(an['Z-score']|an['IQR']) & an.date.str.startswith(self.m)];self.table(l,flags[['date','category','amount','Z-score','IQR']]);self.label(l,'僅使用有標記的合成資料評估');self.table(l,anomaly_metrics(an))
        l=self.page('消費分群');self.label(l,'K-means 對月份而非個人分群；特徵為標準化的分類占比與總支出。');scores,groups=clusters(df);self.table(l,scores);self.table(l,groups)
        l=self.page('策略模擬');self.label(l,'使用相同消費需求模擬支出上限。延後消費不等於實際節省；分類策略平均分配預算。');spin=QSpinBox();spin.setRange(1,10000000);spin.setValue(int(bt[bt.category=='All'].amount.iloc[0]) if not bt[bt.category=='All'].empty else 10000);l.addWidget(spin);out=QVBoxLayout();l.addLayout(out)
        def run():
            while out.count():out.takeAt(0).widget().deleteLater()
            self.table(out,simulate(df,self.m,spin.value()))
        self.button(l,'比較策略',run);run()
        l=self.page('儲蓄目標');self.label(l,'手動追蹤儲蓄，金額不會自動從交易扣除。');gt=self.table(l,self.db.frame('SELECT * FROM saving_goals'));bar=QHBoxLayout();l.addLayout(bar);self.button(bar,'新增／更新目標',lambda:self.goal(gt));self.button(bar,'刪除目標',lambda:self.remove_goal(gt))
        l=self.page('研究結果');self.label(l,'將分析結果儲存至 SQLite。展示紀錄為合成資料，個人紀錄不是研究參與者資料。');self.button(l,'儲存分析快照',lambda:self.snapshot(pred,df,an,scores));self.table(l,self.db.frame('SELECT id,created,kind FROM analysis_results'));l.addStretch()
        self.nav.setCurrentRow(min(idx,self.tabs.count()-1));self.nav.blockSignals(False);self.navigate(self.nav.currentRow())
    def filter_transactions(self,table,text):
        query=text.strip().casefold()
        for i in range(table.rowCount()):
            match=any(query in table.item(i,j).text().casefold() for j in range(table.columnCount()) if table.item(i,j) is not None)
            table.setRowHidden(i,not match)
        table.clearSelection()
        table.setCurrentItem(None)
    def edit_selected_transaction(self,table):
        id=self.selected(table)
        if id is None:
            QMessageBox.information(self,'提示','請先選取一筆交易。')
            return
        self.edit(id)
    def selected(self,t):
        row=t.currentRow()
        if row<0 or t.isRowHidden(row) or not t.selectedItems():return None
        item=t.item(row,0)
        return int(item.text()) if item is not None else None
    def edit(self,id=None):
        dlg=QDialog(self);dlg.setWindowTitle('交易紀錄');f=QFormLayout(dlg);day=QDateEdit(self.month.date());day.setCalendarPopup(True);kind=QComboBox();kind.addItem('支出','Expense');kind.addItem('收入','Income');cat=QComboBox();cat.setEditable(True);cat.addItems([tr(c) for c in CATEGORIES+['Allowance','Salary']]);amt=QSpinBox();amt.setRange(1,10000000);note=QLineEdit()
        if id is not None:
            r=self.db.frame('SELECT * FROM transactions WHERE id=?',(id,)).iloc[0];day.setDate(QDate.fromString(r.date,'yyyy-MM-dd'));kind.setCurrentIndex(kind.findData(r.type));cat.setCurrentText(tr(r.category));amt.setValue(int(r.amount));note.setText(r.notes or '')
        for n,w in [('日期',day),('類型',kind),('分類',cat),('金額 NT$',amt),('備註',note)]:f.addRow(n,w)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel);buttons.button(QDialogButtonBox.StandardButton.Ok).setText("確定");buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("取消");f.addRow(buttons);buttons.accepted.connect(dlg.accept);buttons.rejected.connect(dlg.reject)
        if dlg.exec():
            try:self.db.transaction(day.date().toString('yyyy-MM-dd'),kind.currentData(),REVERSE.get(cat.currentText(),cat.currentText()),amt.value(),note.text(),id);self.month.blockSignals(True);self.month.setDate(day.date());self.month.blockSignals(False);self.refresh()
            except ValueError as ex:QMessageBox.warning(self,'輸入錯誤',tr(ex))
    def delete(self,t):
        id=self.selected(t)
        if id is None:
            QMessageBox.information(self,'提示','請先選取一筆交易。')
            return
        if id is not None and QMessageBox.question(self,'刪除','確定刪除選取的交易？')==QMessageBox.StandardButton.Yes:self.db.execute('DELETE FROM transactions WHERE id=?',(id,));self.refresh()
    def budget(self):
        c,ok=QInputDialog.getItem(self,'預算','分類',[tr(c) for c in ['All']+CATEGORIES],0,False)
        if ok:
            a,ok=QInputDialog.getInt(self,'預算','金額 NT$',10000,1,10000000)
            if ok:self.db.execute('INSERT OR REPLACE INTO budgets VALUES(?,?,?)',(self.m,REVERSE.get(c,c),a));self.refresh()
    def remove_budget(self,t):
        if t.currentRow()>=0:self.db.execute('DELETE FROM budgets WHERE month=? AND category=?',(self.m,REVERSE.get(t.item(t.currentRow(),0).text(),t.item(t.currentRow(),0).text())));self.refresh()
    def goal(self,t):
        id=self.selected(t);name,ok=QInputDialog.getText(self,'儲蓄目標','名稱',text=t.item(t.currentRow(),1).text() if id else '')
        if not ok or not name.strip():return
        target,ok=QInputDialog.getInt(self,'儲蓄目標','目標金額',10000,1,10000000)
        if not ok:return
        saved,ok=QInputDialog.getInt(self,'儲蓄目標','已儲蓄',0,0,10000000)
        if ok:
            if id:self.db.execute('UPDATE saving_goals SET name=?,target=?,saved=? WHERE id=?',(name,target,saved,id))
            else:self.db.execute('INSERT INTO saving_goals(name,target,saved) VALUES(?,?,?)',(name,target,saved))
            self.refresh()
    def remove_goal(self,t):
        id=self.selected(t)
        if id:self.db.execute('DELETE FROM saving_goals WHERE id=?',(id,));self.refresh()
    def snapshot(self,pred,df,an,scores):
        data={'month':self.m,'source':'synthetic' if self.demo else 'personal','forecast':pred,'forecast_metrics':evaluate_forecast(df).to_dict('records'),'anomaly_metrics':anomaly_metrics(an).to_dict('records'),'clustering':scores.to_dict('records')};self.db.execute('INSERT INTO analysis_results(kind,result) VALUES(?,?)',('snapshot',json.dumps(data)));self.refresh()
if __name__=='__main__':
    app=QApplication(sys.argv);QLocale.setDefault(QLocale(QLocale.Language.Chinese, QLocale.Country.Taiwan));translator=QTranslator(app);translator.load("qtbase_zh_TW",QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath));app.installTranslator(translator);
    for family in ["Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC", "Microsoft YaHei"]:
        if family in {f.name for f in font_manager.fontManager.ttflist}:
            rcParams["font.family"]=family;break
    rcParams["axes.unicode_minus"]=False
    apply_theme(app);w=Window();w.show();sys.exit(app.exec())
