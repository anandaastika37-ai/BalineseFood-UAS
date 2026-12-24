import pandas as pd

columns = [
    "id",
    "nama_makanan",
    "kategori",
    "deskripsi",
    "bahan",
    "bumbu",
    "cara_pembuatan",
    "asal_daerah",
    "sejarah",
    "cita_rasa",
    "keunikan",
    "sumber"
]

df = pd.DataFrame(columns=columns)
df.to_csv('dataset_makanan_bali_baru.csv', index=False)

print(df)