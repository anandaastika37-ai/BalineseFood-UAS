import Navbar from "../components/navbar";
import Footer from "../components/footer";

export default function MainLayout({children}){
    return(
        <>
        <Navbar></Navbar>
        <main>
            {children}
        </main>
        <Footer></Footer>
        </>
    )
}