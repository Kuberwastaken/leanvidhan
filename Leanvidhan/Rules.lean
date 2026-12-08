import Leanvidhan.Rules.Opening
import Leanvidhan.Rules.PartI
import Leanvidhan.Rules.PartII
import Leanvidhan.Rules.PartIII
import Leanvidhan.Rules.PartIV
import Leanvidhan.Rules.PartIVA
import Leanvidhan.Rules.PartV_50
import Leanvidhan.Rules.PartV_100
import Leanvidhan.Rules.PartV_150
import Leanvidhan.Rules.PartVI_150
import Leanvidhan.Rules.PartVI_200
import Leanvidhan.Rules.PartVIII
import Leanvidhan.Rules.PartIX
import Leanvidhan.Rules.PartIXA
import Leanvidhan.Rules.PartIXB
import Leanvidhan.Rules.PartX
import Leanvidhan.Rules.PartXI
import Leanvidhan.Rules.PartXII_250
import Leanvidhan.Rules.PartXII_300
import Leanvidhan.Rules.PartXIII
import Leanvidhan.Rules.PartXIV
import Leanvidhan.Rules.PartXIVA
import Leanvidhan.Rules.PartXV
import Leanvidhan.Rules.PartXVI
import Leanvidhan.Rules.PartXVII
import Leanvidhan.Rules.PartXVIII
import Leanvidhan.Rules.PartXIX
import Leanvidhan.Rules.PartXX
import Leanvidhan.Rules.PartXXI_350
import Leanvidhan.Rules.PartXXII
namespace Vidhan

/-- The whole Constitution in force, read. -/
def readings : List Reading := opening_readings ++ partI_readings ++ partII_readings ++ partIII_readings ++ partIV_readings ++ partIVA_readings ++ partV_50_readings ++ partV_100_readings ++ partV_150_readings ++ partVI_150_readings ++ partVI_200_readings ++ partVIII_readings ++ partIX_readings ++ partIXA_readings ++ partIXB_readings ++ partX_readings ++ partXI_readings ++ partXII_250_readings ++ partXII_300_readings ++ partXIII_readings ++ partXIV_readings ++ partXIVA_readings ++ partXV_readings ++ partXVI_readings ++ partXVII_readings ++ partXVIII_readings ++ partXIX_readings ++ partXX_readings ++ partXXI_350_readings ++ partXXII_readings

theorem how_many_rules : (readings.map (fun r => r.rules.length)).foldl (· + ·) 0 = 2623 := by decide +kernel

theorem how_many_read : readings.length = 472 := by decide +kernel

end Vidhan
