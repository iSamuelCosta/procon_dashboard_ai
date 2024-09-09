from fpdf import FPDF
from fpdf.fonts import FontFace

class PDF(FPDF):
    def __init__(self, dt_in, dt_fin):
        super().__init__()
        self.dt_in = dt_in
        self.dt_fin = dt_fin

    def header(self):
        # Logo
        self.image('imagens/Logos PROCON-02.jpg', 75, 8, 60)
        # Arial bold 15
        self.set_font('Arial', '', 8)
        # Move to the right
        self.ln(8)
        # Title
        
        self.cell(0, 5, 'Av. Benjamin Magalhães, 03 - Bairro Tibery | Uberlândia - MG | CEP: 38405-040', 0, 1, 'C')
        self.cell(0, 5, 'Fones: 151 - (34) 3291-1600', 0, 1, 'C')
        self.set_font('Arial', '', 5)
        self.cell(0, 5, f'Relatório de {self.dt_in} a {self.dt_fin}', 0, 1, 'C')
        
        # Line break
        

    # Page footer
    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        # Arial italic 8
        self.set_font('Arial', 'I', 8)
        # Page number
        self.cell(0, 10, 'Página ' + str(self.page_no()) + '/{nb}', 0, 0, 'C')
    def create_table(self, df):
        self.set_font('Arial', size = 10)
        DF=df
        DF = DF.applymap(str)
        COLUMNS = [list(DF)]  # Get list of dataframe columns
        ROWS = DF.values.tolist()  # Get list of dataframe rows
        DATA = COLUMNS + ROWS
        blue = (0, 0, 0)
        grey = (128, 128, 128)
        headings_style = FontFace(emphasis="ITALICS", color=blue, fill_color=grey,)

        with self.table(
            line_height=self.font_size*1.5,
            text_align="CENTER",
            width=190,
            headings_style=headings_style
        ) as table:
            for data_row in DATA:
                row = table.row()
                for datum in data_row:
                    row.cell(datum)













class PDF2(FPDF):
    def __init__(self):
        super().__init__()
        

    def header(self):
        # Logo
        self.image('imagens/Logos PROCON-02.jpg', 75, 8, 60)
        # Arial bold 15
        self.set_font('Arial', '', 8)
        # Move to the right
        self.ln(15)
        # Title
        

        # Line break
        

    # Page footer
    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        # Arial italic 8
        self.set_font('Arial', 'I', 8)
        # Page number
        self.cell(0, 10, 'Página ' + str(self.page_no()) + '/{nb}', 0, 0, 'C')
    def create_table(self, df, col_width):
        self.set_font('Arial', 'B', 12)
        
        # Cabeçalho da tabela
        header = list(df.columns)
        
        # Desenha o cabeçalho
        for col in header:
            self.cell(col_width, 10, str(col), 1, 0, 'C')
        self.ln()
        self.set_font('Arial', '', 8)
        
        # Desenha os dados
        for _, row in df.iterrows():
            for col in header:
                data = str(row[col])
                lines = self.get_string_height(data) / 4.2
                if lines > 1:  # Se houver mais de uma linha de texto
                    lines = int(lines)
                    cell_height = 5 * lines
                    self.multi_cell(col_width, 5, data, 1, 'C')
                else:
                    cell_height = 10
                    self.cell(col_width, cell_height, data, 1, 0, 'C')
            self.ln()


