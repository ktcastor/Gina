# Gina
Codigo de programación Gina

Hasta el momento puedes asignar variales enteras
int a = 20
Imprimir texto y variables con la función print
print("Hola Mundo")
print(a)

Cuando ejecutas el compilador te genera su respectivo código ensamblador,
para que lo compiles con 
nasm -f elf64 ensamble.asm -o ensamble.o

y crees el programa con
ld ensamble.o -o ensamble

y lo ejecutes con
./ensamble
