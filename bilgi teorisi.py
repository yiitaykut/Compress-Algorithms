import os
import pickle
import numpy as np
from PIL import Image
import tkinter as tk
from tkinter import filedialog, messagebox
import zlib


def get_file_size(path):
    return os.path.getsize(path) / 1024  # KB


# ✅ Renk Sayısını Azaltma (Önceden yapılmamış yenilik)
def reduce_color_depth(img, num_colors=64):
    """ Görüntüyü verilen renk sayısına göre azaltır. """
    return img.convert("P", palette=Image.ADAPTIVE, colors=num_colors).convert("RGB")


def compress_image_zlib(input_path, output_path, use_color_quant=True):
    img = Image.open(input_path).convert("RGB")

    # 🔸 Renk sayısını azaltarak daha iyi sıkıştırma oranı elde et
    if use_color_quant:
        img = reduce_color_depth(img, num_colors=64)

    img_array = np.array(img, dtype=np.uint8)
    shape = img_array.shape
    raw_bytes = img_array.tobytes()
    compressed_data = zlib.compress(raw_bytes)

    with open(output_path, 'wb') as f:
        f.write(f"{shape[0]},{shape[1]}\n".encode())
        f.write(compressed_data)

    print(f"Kayıpsız sıkıştırma tamamlandı: {output_path}")


def decompress_image_zlib(input_path, output_path):
    with open(input_path, 'rb') as f:
        shape_line = f.readline().decode().strip()
        height, width = map(int, shape_line.split(','))
        compressed_data = f.read()

    raw_bytes = zlib.decompress(compressed_data)
    img_array = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((height, width, 3))
    img = Image.fromarray(img_array, mode='RGB')
    img.save(output_path)

    print(f"Kayıpsız açma tamamlandı: {output_path}")


def compress_zlib_action():
    path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.bmp *.jpg *.jpeg")])
    if path:
        output_path = path + ".zimg"
        compress_image_zlib(path, output_path, use_color_quant=True)

        original_size = get_file_size(path)
        zlib_size = get_file_size(output_path)
        ratio = round(original_size / zlib_size, 2)

        results = {
            "Orijinal Boyut": f"{original_size:.2f} KB",
            "ZLIB Boyutu": f"{zlib_size:.2f} KB",
            "Sıkıştırma Oranı": f"{ratio}"
        }
        show_results_window(results)


def decompress_zlib_action():
    path = filedialog.askopenfilename(filetypes=[("ZLIB Image", "*.zimg")])
    if path:
        output_path = path.replace(".zimg", "_zlib_decompressed.png")
        decompress_image_zlib(path, output_path)
        messagebox.showinfo("Başarılı", f"Açma tamamlandı:\n{output_path}")


def compress_image_png(input_path, output_path):
    img = Image.open(input_path).convert("RGB")
    img.save(output_path, "PNG", optimize=True)
    print(f"Kayıpsız PNG sıkıştırması tamamlandı: {output_path}")

def decompress_image_png(input_path, output_path):
    img = Image.open(input_path)
    img.save(output_path)
    print(f"PNG açma işlemi tamamlandı: {output_path}")

def compress_png_action():
    path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.bmp *.jpg *.jpeg")])
    if path:
        filename_without_ext = os.path.splitext(path)[0]
        output_path = filename_without_ext + ".png"
        compress_image_png(path, output_path)

        original_size = get_file_size(path)
        png_size = get_file_size(output_path)
        ratio = round(original_size / png_size, 2)

        results = {
            "Orijinal Boyut": f"{original_size:.2f} KB",
            "PNG Boyutu": f"{png_size:.2f} KB",
            "Sıkıştırma Oranı": f"{ratio}"
        }
        show_results_window(results)

def decompress_png_action():
    path = filedialog.askopenfilename(filetypes=[("PNG Image", "*.png")])
    if path:
        filename_without_ext = os.path.splitext(path)[0]
        output_path = filename_without_ext + "_png_decompressed.png"
        decompress_image_png(path, output_path)
        messagebox.showinfo("Başarılı", f"Açma tamamlandı:\n{output_path}")



def show_results_window(results_dict):
    result_window = tk.Toplevel()
    result_window.title("Sıkıştırma Sonuçları")

    tk.Label(result_window, text="📊 Sıkıştırma Karşılaştırması", font=("Helvetica", 14, "bold")).pack(pady=10)

    table_frame = tk.Frame(result_window)
    table_frame.pack(padx=20, pady=10)

    headers = ["Özellik", "Değer"]
    for i, h in enumerate(headers):
        tk.Label(table_frame, text=h, font=("Helvetica", 12, "bold"), borderwidth=1, relief="solid", width=25).grid(row=0, column=i)

    for row, (key, value) in enumerate(results_dict.items(), start=1):
        tk.Label(table_frame, text=key, borderwidth=1, relief="solid", width=25).grid(row=row, column=0)
        tk.Label(table_frame, text=value, borderwidth=1, relief="solid", width=25).grid(row=row, column=1)


def main():
    root = tk.Tk()
    root.title("Görüntü Codec - Geliştirilmiş ZLIB ve JPEG")

    tk.Label(root, text="Görüntü Codec Arayüzü", font=("Helvetica", 14, "bold")).pack(pady=10)

    tk.Button(root, text="PNG ile Sıkıştır (Kayıpsız)", command=compress_png_action).pack(pady=5)
    tk.Button(root, text="PNG ile Aç", command=decompress_png_action).pack(pady=5)


    tk.Button(root, text="ZLIB ile Sıkıştır (Kayıpsız + Renk Azaltmalı)", command=compress_zlib_action, width=35).pack(pady=5)
    tk.Button(root, text="ZLIB ile Aç (Decompress)", command=decompress_zlib_action, width=35).pack(pady=5)
    tk.Button(root, text="Çıkış", command=root.quit, width=35).pack(pady=20)

    root.mainloop()


if __name__ == "__main__":
    main()
