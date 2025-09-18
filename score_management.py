import mysql.connector
import tkinter as tk
from tkinter import messagebox

# mysql 명령어 클래스
class MYSQL:
    def __init__(self, config):
        self.config = config

    def __connect(self):
        try:
            conn = mysql.connector.connect(**self.config)
            return conn, conn.cursor()
        except mysql.connector.Error as err:
            print(f"Error connectiong to Database: {err}")
            return None, None
    
    def add_score(self, grade, class_number, number, name, score):
        conn, cursor = self.__connect()
        if conn is None:
            return False

        query = 'INSERT INTO scores (grade, class_number, number, name, score) VALUES (%s, %s, %s, %s, %s)'
        try:
            cursor.execute(query, (grade, class_number, number, name, score))
            conn.commit()
            return True
        except mysql.connector.Error as err:
            print(f"Error adding scores: {err}")
            return False
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def modify_score(self, grade, class_number, number, score):
        conn, cursor = self.__connect()
        if conn is None:
            return False

        query = 'UPDATE scores SET score = %s WHERE grade = %s and class_number = %s and number = %s'
        try:
            cursor.execute(query, (score, grade, class_number, number))
            conn.commit()
            return cursor.rowcount > 0
        except mysql.connector.Error as err:
            print(f"Error updating score: {err}")
            return False
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def search_score(self, grade, class_number, number):
        conn, cursor = self.__connect()
        if conn is None:
            return []

        query = "SELECT grade, class_number, number, name, score FROM scores WHERE grade = %s and class_number = %s and number = %s"
        scores = []
        try:
            cursor.execute(query, (grade, class_number, number))
            scores = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching scores: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()
        return scores

    def get_all_scores(self):
        conn, cursor = self.__connect()
        if conn is None:
            return []

        query = "SELECT grade, class_number, number, name, score FROM scores ORDER BY grade ASC, class_number ASC, number ASC"
        scores = []
        try:
            cursor.execute(query)
            scores = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching scores: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()
        return scores

# tkinter 클래스
class Window(tk.Tk):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.title("성적 관리")
        self.geometry("300x700")
        
        self.create_widget()
        self.refresh_list()

    def create_widget(self):
        # 성적 입력란
        add_frame = tk.LabelFrame(self, text="성적 입력")
        add_frame.pack(padx=10, pady=5, fill='x')

        tk.Label(add_frame, text="학년").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.grade_entry = tk.Entry(add_frame, width=30)
        self.grade_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(add_frame, text="반").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.class_entry = tk.Entry(add_frame, width=30)
        self.class_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(add_frame, text="번호").grid(row=2, column=0, padx=5, pady=2, sticky='w')
        self.number_entry = tk.Entry(add_frame, width=30)
        self.number_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Label(add_frame, text="이름").grid(row=3, column=0, padx=5, pady=2, sticky='w')
        self.name_entry = tk.Entry(add_frame, width=30)
        self.name_entry.grid(row=3, column=1, padx=5, pady=2)

        tk.Label(add_frame, text="점수").grid(row=4, column=0, padx=5, pady=2, sticky='w')
        self.score_entry = tk.Entry(add_frame, width=30)
        self.score_entry.grid(row=4, column=1, padx=5, pady=2)

        add_button = tk.Button(add_frame, text="등록", command=self.add_score_gui)
        add_button.grid(row=5, columnspan=2, pady=5, sticky='s')

        #성적 수정
        modify_frame = tk.LabelFrame(self, text="성적 수정")
        modify_frame.pack(padx=10, pady=5, fill="both")

        tk.Label(modify_frame, text="학년").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.m_grade_entry = tk.Entry(modify_frame, width=30)
        self.m_grade_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(modify_frame, text="반").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.m_class_entry = tk.Entry(modify_frame, width=30)
        self.m_class_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(modify_frame, text="번호").grid(row=2, column=0, padx=5, pady=2, sticky='w')
        self.m_number_entry = tk.Entry(modify_frame, width=30)
        self.m_number_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Label(modify_frame, text="점수").grid(row=3, column=0, padx=5, pady=2, sticky='w')
        self.m_score_entry = tk.Entry(modify_frame, width=30)
        self.m_score_entry.grid(row=3, column=1, padx=5, pady=2)

        modify_button =tk.Button(modify_frame, text="수정", command=self.modify_score_gui)
        modify_button.grid(row=4, columnspan=2, pady=2)

        #성적 조회
        search_frame = tk.LabelFrame(self, text="성적 조회")
        search_frame.pack(padx=10, pady=5, fill="both")

        search_all_button = tk.Button(search_frame, text="전체 조회", command=self.search_all_score_gui)
        search_all_button.pack(pady=2)

        search_detail_frame = tk.LabelFrame(search_frame, text="학생 조회")
        search_detail_frame.pack(padx=10, pady=5, fill='both')

        tk.Label(search_detail_frame, text="학년").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.s_grade_entry = tk.Entry(search_detail_frame, width=28)
        self.s_grade_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(search_detail_frame, text="반").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.s_class_entry = tk.Entry(search_detail_frame, width=28)
        self.s_class_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(search_detail_frame, text="번호").grid(row=2, column=0, padx=5, pady=2, sticky='w')
        self.s_number_entry = tk.Entry(search_detail_frame, width=28)
        self.s_number_entry.grid(row=2, column=1, padx=5, pady=2)

        search_detail_button = tk.Button(search_detail_frame, text="조회", command=self.search_score_gui)
        search_detail_button.grid(row=3, columnspan=2, pady=2)

        #출력란
        list_frame = tk.LabelFrame(self, text="성적 목록")
        list_frame.pack(padx=5, pady=5, fill="both", expand=True)

        self.score_list = tk.Listbox(list_frame, height=5)
        self.score_list.pack(padx=5, pady=5, fill='both', expand=True)

        refresh_button = tk.Button(self, text="새로고침", command=self.refresh_list)
        refresh_button.pack(pady=5)

    def add_score_gui(self):
        grade = self.grade_entry.get()
        class_number = self.class_entry.get()
        number = self.number_entry.get()
        name = self.name_entry.get()
        score = self.score_entry.get()

        if not grade or not class_number or not number or not name or not score:
            messagebox.showwarning("입력 오류", "모든 필드를 입력해주세요.")
            return

        try:
            grade = int(grade)
            class_number = int(class_number)
            number = int(number)
            score = int(score)
        except ValueError:
            messagebox.showwarning("입력 오류", "학년, 반, 번호, 점수는 숫자를 입력해주세요.")
            return
        
        if self.manager.add_score(grade, class_number, number, name, score):
            messagebox.showinfo("성공", "입력 완료")
            self.grade_entry.delete(0, tk.END)
            self.class_entry.delete(0, tk.END)
            self.number_entry.delete(0, tk.END)
            self.name_entry.delete(0, tk.END)
            self.score_entry.delete(0, tk.END)
        else:
            messagebox.showerror("오류", "성적 입력 실패")
    
    def modify_score_gui(self):
        grade = self.m_grade_entry.get()
        class_number = self.m_class_entry.get()
        number = self.m_number_entry.get()
        score = self.m_score_entry.get()

        if not grade or not class_number or not number or not score:
            messagebox.showwarning("입력 오류", "모든 필드를 입력해주세요.")
            return

        try:
            grade = int(grade)
            class_number = int(class_number)
            number = int(number)
            score = int(score)
        except ValueError:
            messagebox.showwarning("입력 오류", "모든 필드는 숫자를 입력해주세요.")
            return

        if self.manager.modify_score(grade, class_number, number, score):
            messagebox.showinfo("성공", "수정 완료")
            self.m_grade_entry.delete(0, tk.END)
            self.m_class_entry.delete(0, tk.END)
            self.m_number_entry.delete(0, tk.END)
            self.m_score_entry.delete(0, tk.END)
        else:
            messagebox.showerror("오류", "수정 실패")

    def search_all_score_gui(self):
        scores = self.manager.get_all_scores()
        self.refresh_list()
        if scores:
            for s in scores:
                self.score_list.insert(tk.END, f"{s[0]}{s[1]:03}{s[2]:03} {s[3]} : {s[4]}")
        else:
            self.score_list.insert(tk.END, "등록된 점수가 없습니다.")

    def search_score_gui(self):
        grade = self.s_grade_entry.get()
        class_number = self.s_class_entry.get()
        number = self.s_number_entry.get()

        if not grade or not class_number or not number:
            messagebox.showwarning("입력 오류", "모든 란을 정확히 기입해주세요.")
            return
        
        try:
            grade = int(grade)
            class_number = int(class_number)
            number = int(number)
        except ValueError:
            messagebox.showwarning("입력 오류", "모두 숫자를 입력해주세요.")
            return
        self.refresh_list()
        if (scores := self.manager.search_score(grade, class_number, number)):
            messagebox.showinfo("성공", "조회 성공")
            self.s_grade_entry.delete(0, tk.END)
            self.s_class_entry.delete(0, tk.END)
            self.s_number_entry.delete(0, tk.END)

            for s in scores:
                self.score_list.insert(tk.END, f"{s[0]}{s[1]:03}{s[2]:03} {s[3]} : {s[4]}")
        else:
            self.score_list.insert(tk.END, "찾으시는 학생 정보가 없습니다.")

    def refresh_list(self):
        self.score_list.delete(0, tk.END)

# 실행문
if __name__ == "__main__":
    config = {
        'user': 'jimin',
        'password': '@wlals1130',
        'host': '127.0.0.1',
        'database': 'store_manage'
    }

    manager = MYSQL(config)
    app = Window(manager)
    app.mainloop()