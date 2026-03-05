from monitor import *
from website import *
import argparse
import time

def main():
    monitor = Monitor()
    
    parser = argparse.ArgumentParser(description="Look up for websites in json file and check out their status")
    
    parser.add_argument("-i","--input_file", required=True, metavar="input_file", type=str, help="enter the json file with de information of the websites")
    parser.add_argument("-o", "--output_file",default="reporte.json", type=str, help="enter the json file to save de information of the websites")
    parser.add_argument("-w", "--workers",default="5", type=int, help="enter the cuantity of workes you want in paralel" )
    args = parser.parse_args()
    
    input_file= args.input_file
    
    monitor.cargar_desde_archivo(args.input_file)
    
    start = time.time()
    monitor.ejecutar_chequeo_paralelo()
    end = time.time()
    
    
    print(monitor)
    print(f"el tiempo de trabajo fue de: {end - start}")
    
    monitor.guardar_reporte(args.output_file)
        
if __name__ == "__main__":
    main()
    