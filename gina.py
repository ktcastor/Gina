"""
Este es el compilador de mi lenguaje de programación Gina, el cual 
traduce su codigo gina a ensamblador directamente.

por lo que lo vuelve un lenguaje de bajo nivel al igual que C, pero
con sintaxis más amigable parecida a la de python.

Espero y les guste...

El compilador tiene licencia GPLV3 por lo que es accesible para toda la 
comunidad, 100% software libre.

por el momento solo puede trabajar con arquitecturas x86_64

"""

#Clase que crea el compilador del lenguaje de programación Gina
class Gina:

    #Definimos su constructor, por el momento solo establece un atributo llamado script  y el nombre final del archivo asm
    def __init__(self,fileName="ensamble.asm"):
        self.script = ""
        self.fileName =fileName

    #Función para cargar un script con sintaxis GIna
    def load(self, script=""):
        self.script = script
        self.variables = []

    #Función que ejecuta el compilador del programa
    def compile(self):

        #Variable que almacena la sección en ensamblador donde se almacenan las variables
        asm_code = "section .data\n"
        #Contador que servirá para crear variables dinamicas cuando se requierán 
        counter = 0
        #Contador que servira para crear loops en ensamblador
        loops = 0
        #En data sección almacenaremos todas las variables del ensamblador y al final la juntamos con la sección
        data_section = ""
        #En text_setcion ira toda la logica del programa en ensamblador
        text_section = "section .text\n    global _start\n\n_start:\n"

        #Creamos un buffer o espacio de memeria para la conversion a enteros
        data_section += "    buffer_int times 32 db 0\n"
        #Salto de lina
        data_section += "    nl db 0xA\n"

        #Recorremos cada una de las lineas del código Gina
        for line in self.script.splitlines():

            #Detectamos comentarios
            if "#" in line:
                continue

            #Si detectamos una variable entera la implementamos y almacenamos en ensamblador 
            if "int" in line  and "=" in line:

                words = line.split()
                variable = words[1]
                value = words[3]
                asm_code += f"    {variable} dq {value}\n"
                self.variables.append(variable)

            #Si detectamos que se llama a la función nativa print de Gina, Extraemos el valor a imprimir
            #Detectamos si ya existe esa variable en memoria si no la asignamos dinamicamente
            #para al final imprimir el mensaje.
            if "print" in line:
                start = line.find("(") + 1
                end = line.rfind(")")
                contenido = line[start:end].strip()

                if (contenido.startswith('"') and contenido.endswith('"')) or \
                   (contenido.startswith("'") and contenido.endswith("'")):
                    contenido = contenido[1:-1]

                    counter += 1
                    dvr_label = f"dvr{counter}"
                    len_label = f"len{counter}"

                    data_section += f'    {dvr_label} db "{contenido}", 0xA\n'
                    data_section += f'    {len_label} equ $ - {dvr_label}\n\n'

                    text_section += f"    ; imprimimos {contenido}\n"
                    text_section += f"    mov rax, 1\n"
                    text_section += f"    mov rdi, 1\n"
                    text_section += f"    mov rsi, {dvr_label}\n"
                    text_section += f"    mov rdx, {len_label}\n"
                    text_section += f"    syscall\n\n"

                #Si no es un valor directo introducido, entonces imprimimos la variable solicitada
                else:
                    variable = contenido

                    if variable in self.variables:

                        text_section += f"    ; Converir variable {variable} a ANCII\n"
                        text_section += f"    mov rax, [{variable}]\n"
                        text_section += f"    mov rcx, 10\n"                # usar RCX como divisor
                        text_section += f"    mov rsi, buffer_int + 19\n"

                        text_section += f"\n"

                        text_section += f"    convert_{loops}:\n"
                        text_section += f"    xor rdx, rdx\n"
                        text_section += f"    div rcx\n"                   # dividir entre RCX
                        text_section += f"    add dl, '0'\n"
                        text_section += f"    dec rsi\n"
                        text_section += f"    mov byte [rsi], dl\n"
                        text_section += f"    test rax, rax\n"
                        text_section += f"    jnz convert_{loops}\n"

                        text_section += f"\n"

                        text_section += f"    ; imprimir variable {variable}\n"
                        text_section += f"    mov rax, 1\n"
                        text_section += f"    mov rdi, 1\n"
                        text_section += f"    mov rdx, buffer_int + 19\n"  # longitud = fin - inicio
                        text_section += f"    sub rdx, rsi\n"
                        text_section += f"    syscall\n"
                        text_section += f"\n"

                        text_section += f"    ; salto de línea\n"
                        text_section += f"    mov rax, 1\n"
                        text_section += f"    mov rdi, 1\n"
                        text_section += f"    mov rsi, nl\n"
                        text_section += f"    mov rdx, 1\n"
                        text_section += f"    syscall\n"
                        text_section += f"\n"
                                                
                    else:
                        print(f"Error: La variable {variable} no esta definida en el código")

                    loops += 1


        # Finalizar el programa con un exit
        text_section += "    mov rax, 60\n"
        text_section += "    xor rdi, rdi\n"
        text_section += "    syscall\n"

        #Ensamblamos el programa
        asm_code += data_section + "\n" + text_section

        #Informamos al usuario del codigo generado con exito
        print("Código ensamblador generado...")

        #Creamos el archivo que contendra el código ensamblador de nuestra aplicación
        with open(self.fileName,"w") as f:
            f.write(asm_code)

#Esta parte del código solo se ejecuta si este es el archivo principal que se esta ejecutando en python
if __name__ == "__main__":

    #Ejemplo de como se implementa el código Gina
    ginaCode = """
    
    #Creación de variables enteras en Gina
    int a = 1520
    int b = 100

    #Función para imprimir texto en consola
    print("Hola por parte de su amiga cassie :)")
    print("Utilizando mi lenguje de programación gina")

    #La función print también puede imprimir el contenido de las variables
    print(a)
    print(b)

    """

    #Creamos una instancia del compilador
    gina = Gina()

    #Cargamos el script de Gina
    gina.load(script=ginaCode)

    #Ejecutamos el compilador
    gina.compile()