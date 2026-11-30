import java.io.*;
import java.nio.*;
import java.security.MessageDigest;
import java.util.HexFormat;

public class Algoritmos {
    static int quickselect(int[] a, int k) {
        if (k < 1 || k > a.length) throw new IllegalArgumentException("Posicion fuera del arreglo");
        int objetivo = k - 1, izq = 0, der = a.length - 1;
        while (izq < der) {
            int pivote = a[izq + (der - izq) / 2];
            int i = izq - 1, j = der + 1;
            while (true) {
                do { i++; } while (a[i] < pivote);
                do { j--; } while (a[j] > pivote);
                if (i >= j) break;
                int temp = a[i];
                a[i] = a[j];
                a[j] = temp;
            }
            if (objetivo <= j) der = j;
            else izq = j + 1;
        }
        return a[izq];
    }

    static long quickselect(long[] a, int k) {
        if (k < 1 || k > a.length) throw new IllegalArgumentException("Posicion fuera del arreglo");
        int objetivo = k - 1, izq = 0, der = a.length - 1;
        while (izq < der) {
            long pivote = a[izq + (der - izq) / 2];
            int i = izq - 1, j = der + 1;
            while (true) {
                do { i++; } while (a[i] < pivote);
                do { j--; } while (a[j] > pivote);
                if (i >= j) break;
                long temp = a[i];
                a[i] = a[j];
                a[j] = temp;
            }
            if (objetivo <= j) der = j;
            else izq = j + 1;
        }
        return a[izq];
    }

    static class Matriz {
        final int n;
        final boolean plana;
        final int[] datos;
        final int[][] filas;

        Matriz(int n, boolean plana) {
            this.n = n;
            this.plana = plana;
            datos = plana ? new int[n * n] : null;
            filas = plana ? null : new int[n][n];
        }

        int[] fila(int i) { return plana ? datos : filas[i]; }
        int inicio(int i) { return plana ? i * n : 0; }

        void copiar(Matriz origen, int i, int j, int p, int q, int lado) {
            for (int r = 0; r < lado; r++) {
                System.arraycopy(origen.fila(i + r), origen.inicio(i + r) + j,
                                 fila(p + r), inicio(p + r) + q, lado);
            }
        }

        Matriz[] cuadrantes() {
            int h = n / 2;
            Matriz[] partes = new Matriz[4];
            for (int t = 0; t < 4; t++) {
                partes[t] = new Matriz(h, plana);
                partes[t].copiar(this, t / 2 * h, t % 2 * h, 0, 0, h);
            }
            return partes;
        }
    }

    static Matriz combinar(Matriz a, Matriz b, int signo) {
        Matriz c = new Matriz(a.n, a.plana);
        for (int i = 0; i < a.n; i++) {
            int[] u = a.fila(i), v = b.fila(i), w = c.fila(i);
            int x = a.inicio(i);
            for (int j = x; j < x + a.n; j++) w[j] = u[j] + signo * v[j];
        }
        return c;
    }

    static Matriz tradicional(Matriz a, Matriz b) {
        int n = a.n;
        Matriz c = new Matriz(n, a.plana);
        if (a.plana) {
            int[] u = a.datos, v = b.datos, w = c.datos;
            for (int i = 0; i < n; i++) {
                int inicio = i * n;
                for (int k = 0; k < n; k++) {
                    int valor = u[inicio + k], base = k * n;
                    for (int j = 0; j < n; j++) w[inicio + j] += valor * v[base + j];
                }
            }
        } else {
            for (int i = 0; i < n; i++) {
                int[] u = a.filas[i], w = c.filas[i];
                for (int k = 0; k < n; k++) {
                    int valor = u[k];
                    int[] v = b.filas[k];
                    for (int j = 0; j < n; j++) w[j] += valor * v[j];
                }
            }
        }
        return c;
    }

    static Matriz strassen(Matriz a, Matriz b) {
        if (a.n <= 32) return tradicional(a, b);
        Matriz[] u = a.cuadrantes(), v = b.cuadrantes();
        Matriz p1 = strassen(combinar(u[0], u[3], 1), combinar(v[0], v[3], 1));
        Matriz p2 = strassen(combinar(u[2], u[3], 1), v[0]);
        Matriz p3 = strassen(u[0], combinar(v[1], v[3], -1));
        Matriz p4 = strassen(u[3], combinar(v[2], v[0], -1));
        Matriz p5 = strassen(combinar(u[0], u[1], 1), v[3]);
        Matriz p6 = strassen(combinar(u[2], u[0], -1), combinar(v[0], v[1], 1));
        Matriz p7 = strassen(combinar(u[1], u[3], -1), combinar(v[2], v[3], 1));
        Matriz[] partes = {
            combinar(combinar(combinar(p1, p4, 1), p5, -1), p7, 1),
            combinar(p3, p5, 1),
            combinar(p2, p4, 1),
            combinar(combinar(combinar(p1, p2, -1), p3, 1), p6, 1)
        };
        int h = a.n / 2;
        Matriz c = new Matriz(a.n, a.plana);
        for (int t = 0; t < 4; t++) c.copiar(partes[t], 0, 0, t / 2 * h, t % 2 * h, h);
        return c;
    }

    static DataInputStream abrir(String ruta) throws IOException {
        return new DataInputStream(new BufferedInputStream(new FileInputStream(ruta)));
    }

    static Matriz cargar(String letra, int n, boolean plana) throws IOException {
        Matriz m = new Matriz(n, plana);
        try (DataInputStream f = abrir("datos/" + letra + n + ".bin")) {
            for (int i = 0; i < n; i++) {
                int[] fila = m.fila(i);
                int x = m.inicio(i);
                for (int j = 0; j < n; j++) fila[x + j] = Integer.reverseBytes(f.readInt());
            }
        }
        return m;
    }

    static String resumen(Matriz m) throws Exception {
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        ByteBuffer buf = ByteBuffer.allocate(m.n * 4).order(ByteOrder.LITTLE_ENDIAN);
        for (int i = 0; i < m.n; i++) {
            buf.asIntBuffer().put(m.fila(i), m.inicio(i), m.n);
            sha.update(buf.array());
        }
        return HexFormat.of().formatHex(sha.digest());
    }

    public static void main(String[] args) throws Exception {
        String modo = args[0], formato = args[2];
        int n = Integer.parseInt(args[1]);
        long inicio, ns, valor = 0;
        Matriz resultado = null;
        if (modo.equals("quickselect")) {
            try (DataInputStream f = abrir("datos/q" + formato + ".bin")) {
                if (formato.equals("32")) {
                    int[] a = new int[n];
                    for (int i = 0; i < n; i++) a[i] = Integer.reverseBytes(f.readInt());
                    inicio = System.nanoTime();
                    valor = quickselect(a, (n + 1) / 2);
                } else {
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = Long.reverseBytes(f.readLong());
                    inicio = System.nanoTime();
                    valor = quickselect(a, (n + 1) / 2);
                }
                ns = System.nanoTime() - inicio;
            }
        } else {
            Matriz a = cargar("a", n, formato.equals("1D"));
            Matriz b = cargar("b", n, formato.equals("1D"));
            inicio = System.nanoTime();
            resultado = modo.equals("tradicional") ? tradicional(a, b) : strassen(a, b);
            ns = System.nanoTime() - inicio;
        }
        System.out.println(ns);
        System.out.flush();
        System.in.read();
        System.out.println(resultado == null ? Long.toString(valor) : resumen(resultado));
    }
}
