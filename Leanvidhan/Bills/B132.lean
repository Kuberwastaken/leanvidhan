import Leanvidhan.Lang.Lint
import Leanvidhan.Charter
/-!
# The Constitution (One Hundred and Thirty-second Amendment) Bill, 2026

Bill No. 158-C of 2026, as passed by the Lok Sabha on 1 December 2026.
Source: https://sansad.in/getFile/BillsTexts/LSBillTexts/PassedLoksabha/1581222026100519AM.pdf (sha256 in data/MANIFEST.json)

Every clause is applied to the official text of the Constitution. `within` says which of several like phrases a clause means, where the
bill says it in words ("in clause (3), in the third proviso").

No day has been appointed. 1 January 2027 stands in for it.
-/
namespace Vidhan

bill B132 "The Constitution (One Hundred and Thirty-second Amendment) Bill, 2026" at 20270101 where
  clause "2" in a54 replace "\"State\" includes the National Capital Territory of Delhi and the Union territory of Puducherry." with "\"State\" includes the Union territory of Jammu and Kashmir, the National Capital Territory of Delhi and the Union territory of Puducherry."
  clause "3" in a55 replace "until the relevant figures for the first census taken after the year 2026 have been published" with "until the year 2051"
  clause "4(a)(i)" in a81 replace "five hundred and thirty" with "eight hundred and fifteen"
  clause "4(a)(ii)" in a81 replace "twenty" with "thirty-five"
  clause "4(b)(i)" in a81 replace "until the relevant figures for the first census taken after the year 2026 have been published" with "until the year 2051"
  clause "4(b)(ii)" in a81 replace "2001 census" with "latest published census figures available on the date of the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026"
  clause "5(i)" in a82 replace "until the relevant figures for the first census taken after the year 2026 have been published" with "until the year 2051"
  clause "5(ii)" in a82 replace "on the basis of the 1971 census" with "in accordance with article 334A"
  clause "5(iii)" in a82 replace "2001 census" with "latest published census figures available on the date of the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026"
  clause "6(a)" in a170 replace "five hundred" with "six hundred and fifty"
  clause "6(b)" in a170 replace "until the relevant figures for the first census taken after the year 2026 have been published, be construed as a reference to the 2001 census" with "until the year 2051, be construed as a reference to the latest published census figures available on the date of the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026"
  clause "6(c)(i)" in a170 replace "until the relevant figures for the first census taken after the year 2026 have been published" with "until the year 2051"
  clause "6(c)(ii)" in a170 replace "on the basis of the 1971 census" with "in accordance with article 334A"
  clause "6(c)(iii)" in a170 replace "2001 census" with "latest published census figures available on the date of the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026"
  clause "7" in a330 replace "until the relevant figures for the first census taken after the year 2026 have been published, be construed as a reference to the 2001 census" with "until the year 2051, be construed as a reference to the latest published census figures available on the date of the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026"
  clause "8(a)" in a332 replace "the taking effect, under article 170, of the re-adjustment, on the basis of the first census after the year 2026" with "the readjustment, under article 170, takes effect after the year 2051"
  clause "8(b)" in a332 replace "on the basis of the first census after the year 2026" with "after the year 2051"
  clause "9" in a334A substitute "(1) Notwithstanding anything in the foregoing provisions of this Part or Part VIII, the reservation of seats for women in the House of the People, the Legislative Assembly of a State, the Legislative Assembly of the National Capital Territory of Delhi, the Legislative Assembly of the Union territory of Puducherry and the Legislative Assembly of the Union territory of Jammu and Kashmir shall take effect after the first delimitation exercise undertaken upon the commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026:\nProvided that for the purposes of giving immediate effect to such reservation, the delimitation so undertaken shall provide for an increase of fifty per cent. in-\n(a) the number of seats allocated to each State and Union territory in the House of the People; and\n(b) the total number of seats in the Legislative Assembly of each State and Union territory,\nover and above the number of seats existing immediately before such delimitation.\n(2) The reservation of seats for women in the House of the People, the Legislative Assembly of a State, the Legislative Assembly of the National Capital Territory of Delhi, the Legislative Assembly of the Union territory of Puducherry and the Legislative Assembly of the Union territory of Jammu and Kashmir shall cease to have effect on the expiration of a period of fifteen years from the commencement of the Constitution (One Hundred and Sixth Amendment) Act, 2023 unless Parliament may by law extend the period for such further time as it may specify in this behalf.\n(3) The reservation of seats for women in the House of the People, the Legislative Assembly of a State, the Legislative Assembly of the National Capital Territory of Delhi, the Legislative Assembly of the Union territory of Puducherry and the Legislative Assembly of the Union territory of Jammu and Kashmir shall be allotted by rotation in a State or a Union territory, by such authority and in such manner, as Parliament may by law determine.\n(4) Nothing in this article shall affect any representation in the House of the People, the Legislative Assembly of a State, the Legislative Assembly of the National Capital Territory of Delhi, the Legislative Assembly of the Union territory of Puducherry or the Legislative Assembly of the Union territory of Jammu and Kashmir until the dissolution of the then existing House of the People or the Legislative Assembly of a State or Union territory.\n"

#lint B132
#test B132

end Vidhan
