# Cross-cutting analyses 1-4 from checkbook.csv. PowerShell Import-Csv (quote-safe).
$ErrorActionPreference = 'Stop'
$base = Join-Path $HOME 'opioid-checkbook'
$ck = Import-Csv (Join-Path $base 'checkbook.csv')
function N($v){ $x=0.0; [void][double]::TryParse(($v -replace '[\$,]',''),[ref]$x); $x }
foreach($r in $ck){
  $r | Add-Member sp ([double](N $r.funds_spent)) -Force
  $r | Add-Member cm ([double](N $r.funds_committed)) -Force
  $r | Add-Member tot ([double]((N $r.funds_spent)+(N $r.funds_committed))) -Force
}
$TOT = ($ck | Measure-Object tot -Sum).Sum
$SPENT = ($ck | Measure-Object sp -Sum).Sum

# ---- Primary-bucket classifier (dollar-weighted category mix) ----
function Bucket($r){
  $t = "$($r.addresses_cooccurring)"; $e = "$($r.exhibit_e)"
  # justice/LE flag from legal codes
  if($e -match 'B-I\. First Responders'){return 'First Responders'}
  if($e -match 'A-F\. Treatment for Incarcerated' -or $e -match 'B-D\. Address the Needs of Criminal'){return 'Criminal-Justice / Jails'}
  if($t -match '^Data Collection' -or ($e -match 'A-I\.' -and $t -match 'Data') ){return 'Data/Surveillance'}
  if($t -match '^Infrastructure'){return 'Infrastructure'}
  if($e -match '^\W*B-J\. Leadership' -and $t -match 'Not Specified'){return 'Admin/Coordination'}
  if($t -match '^Treatment'){return 'Treatment'}
  if($t -match '^Recovery'){return 'Recovery Support'}
  if($t -match '^Harm Reduction'){return 'Harm Reduction'}
  if($t -match '^Prevention' -or $t -match '^Family' -or $t -match '^Stigma'){return 'Prevention/Education'}
  if($t -match '^Not Specified' -or $t -eq ''){return 'Not Specified'}
  return 'Other/Mixed'
}
foreach($r in $ck){ $r | Add-Member bucket (Bucket $r) -Force }

"### CROSS-CUT 1 -- DOLLAR-WEIGHTED CATEGORY MIX (primary bucket; total spent+committed = {0:C0})" -f $TOT
$ck | Group-Object bucket | ForEach-Object {
  $d=($_.Group|Measure-Object tot -Sum).Sum
  [pscustomobject]@{Bucket=$_.Name;N=$_.Count;Dollars=$d;Pct=[math]::Round(100*$d/$TOT,1)}
} | Sort-Object Dollars -Descending | Format-Table N,@{n='Dollars';e={'{0:N0}' -f $_.Dollars}},Pct,Bucket -Auto | Out-String -Width 120

# "touches a justice theme" upper bound
$just = $ck | Where-Object { $_.exhibit_e -match 'B-D\.|A-F\.|B-I\.' }
"Programs TOUCHING any criminal-justice/jail/first-responder code: {0}, dollars {1:N0} ({2}% of total)" -f $just.Count, ($just|Measure-Object tot -Sum).Sum, [math]::Round(100*($just|Measure-Object tot -Sum).Sum/$TOT,1)

"`n### CROSS-CUT 3 -- CONCENTRATION (top recipients by spent+committed)"
$byorg = $ck | Group-Object managing_org | ForEach-Object {
  [pscustomobject]@{Org=$_.Name;N=$_.Count;Dollars=($_.Group|Measure-Object tot -Sum).Sum}
} | Sort-Object Dollars -Descending
$top10 = ($byorg | Select-Object -First 10 | Measure-Object Dollars -Sum).Sum
"Unique managing_orgs: {0}" -f $byorg.Count
"Top-10 share of all dollars: {0}%" -f [math]::Round(100*$top10/$TOT,1)
$byorg | Select-Object -First 20 N,@{n='Dollars';e={'{0:N0}' -f $_.Dollars}},Org | Format-Table -Auto | Out-String -Width 120
$cty = ($ck | Where-Object {$_.managing_org -eq 'County'} | Measure-Object tot -Sum).Sum
"Dollars where managing_org = 'County' (SCA/county-run, not named provider): {0:N0} ({1}%)" -f $cty,[math]::Round(100*$cty/$TOT,1)

"`n### CROSS-CUT 2 -- SPEND-DOWN / FORFEITURE RISK"
"Total committed: {0:N0}  |  Total spent: {1:N0}  |  Committed-but-unspent: {2:N0}" -f ($ck|Measure-Object cm -Sum).Sum, $SPENT, (($ck|Measure-Object cm -Sum).Sum - $SPENT)
$unspent = $ck | Where-Object { $_.cm -gt 0 -and $_.sp -eq 0 }
"Programs with committed $ but ZERO spent: {0}, totaling {1:N0}" -f $unspent.Count, ($unspent|Measure-Object cm -Sum).Sum

"`n### CROSS-CUT 4 -- GEOGRAPHIC EQUITY (dollars per overdose death, 2023)"
$od = @{}
Import-Csv (Join-Path $base 'plays\ref\overdose_deaths_by_county.csv') | ForEach-Object {
  $od[($_.county -replace ' County','').Trim()] = [double]$_.deaths
}
$bycounty = $ck | Group-Object county | ForEach-Object {
  $c = ($_.Name -replace ' County','').Trim()
  $d = ($_.Group|Measure-Object tot -Sum).Sum
  $deaths = if($od.ContainsKey($c)){$od[$c]}else{$null}
  [pscustomobject]@{County=$c;Dollars=$d;Deaths=$deaths;PerDeath= if($deaths){[math]::Round($d/$deaths)}else{$null}}
}
"-- Counties by dollars (with $/death) --"
$bycounty | Sort-Object Dollars -Descending | Select-Object -First 15 County,@{n='Dollars';e={'{0:N0}' -f $_.Dollars}},Deaths,@{n='PerDeath';e={if($_.PerDeath){'{0:N0}' -f $_.PerDeath}else{'n/a'}}} | Format-Table -Auto | Out-String -Width 120
"-- Hardest-hit counties: $/death (deaths>=40, lowest spend per death first) --"
$bycounty | Where-Object {$_.Deaths -ge 40} | Sort-Object PerDeath | Select-Object -First 12 County,@{n='Dollars';e={'{0:N0}' -f $_.Dollars}},Deaths,@{n='PerDeath';e={'{0:N0}' -f $_.PerDeath}} | Format-Table -Auto | Out-String -Width 120

# persist machine-readable outputs
$ck | Select-Object county,program_name,managing_org,sp,cm,tot,bucket,exhibit_e,addresses_cooccurring,trust_approved,level | Export-Csv (Join-Path $base 'plays\analysis_programs_bucketed.csv') -NoTypeInformation
$bycounty | Sort-Object Dollars -Descending | Export-Csv (Join-Path $base 'plays\analysis_by_county.csv') -NoTypeInformation
$byorg | Export-Csv (Join-Path $base 'plays\analysis_by_org.csv') -NoTypeInformation
"`n[written] plays\analysis_programs_bucketed.csv, analysis_by_county.csv, analysis_by_org.csv"