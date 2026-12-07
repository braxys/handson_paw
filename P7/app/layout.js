import "./globals.css";
import { KrsProvider } from "../components/KrsContext";
import Navigasi from "../components/Navigasi";

export const metadata = { title: "KRS" };

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body>
        <KrsProvider>
          <Navigasi />
          {children}
        </KrsProvider>
      </body>
    </html>
  );
}
