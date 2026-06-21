# Refinements: clean SPENT-base mix, carceral itemization, money-in vs money-out per county.
$ErrorActionPreference='Stop'
$base = Join-Path $HOME 'opioid-checkbook'
$ck = Import-Csv (Join-Path $base 'checkbook.csv')
function N($v){ $x=0.0; [void][double]::TryParse(($v -replace '[\$,]',''),[ref]$x); $x }
foreach($r in $ck){ $r|Add-Member sp([double](N $r.funds_spent)) -Force; $r|Add-Member cm([double](N $r.funds_committed)) -Force }
$SPENT=($ck|Measure-Object sp -Sum).Sum

# ---- CARCERAL itemization (the real LE/jail money, not jail-MAT framing) ----
"### CARCERAL / LAW-ENFORCEMENT RECIPIENTS (managing_org name match)"
$carcRe='(?i)(prison|correctional|jail|probation|sheriff|district attorney|\bDA\b|prosecut|police|warden|detention)'
$carc = $ck | Where-Object { $_.managing_org -match $carcRe }
"Programs to carceral/LE-named orgs: {0}  | spent {1:N0} | committed {2:N0}" -f $carc.Count,($carc|Measure-Object sp -Sum).Sum,($carc|Measure-Object cm -Sum).Sum
$carc | Group-Object managing_org | ForEach-Object {
 [pscustomobject]@{Org=$_.Name;N=$_.Count;Spent=($_.Group|Measure-Object sp -Sum).Sum;Committed=($_.Group|Measure-Object cm -Sum).Sum}
} | Sort-Object {$_.Spent+$_.Committed} -Descending | Select-Object -First 25 N,@{n='Spent';e={'{0:N0}' -f $_.Spent}},@{n='Committed';e={'{0:N0}' -f $_.Committed}},Org | Format-Table -Auto | Out-String -Width 130

# ---- Mission-drift / non-treatment vendor scan (named in prompt + heuristics) ----
"### MISSION-DRIFT WATCH (for-profit / non-clinical-sounding recipients)"
$watch='(?i)(LUCEO|BIOBOT|Walk It Out|Reset BC|Freedom Healthcare|Special Equestrians|Sweatshirt of Hope|Danny.?s Ride|equestrian|images|media|marketing|llc)'
$ck | Where-Object { $_.managing_org -match $watch } | Group-Object managing_org | ForEach-Object {
 [pscustomobject]@{Org=$_.Name;N=$_.Count;Spent=($_.Group|Measure-Object sp -Sum).Sum;Committed=($_.Group|Measure-Object cm -Sum).Sum}
} | Sort-Object {$_.Spent+$_.Committed} -Descending | Select-Object N,@{n='Spent';e={'{0:N0}' -f $_.Spent}},@{n='Committed';e={'{0:N0}' -f $_.Committed}},Org | Format-Table -Auto | Out-String -Width 130

# ---- MONEY-IN (distributions) vs MONEY-OUT (checkbook spent) per county ----
"### MONEY-IN vs MONEY-OUT per COUNTY (spend-down + equity)"
$din=@{}
Import-Csv (Join-Path $base 'distributions.csv') | ForEach-Object {
  $k=($_.recipient).Trim(); if(-not $din.ContainsKey($k)){$din[$k]=0.0}; $din[$k]+= (N $_.grand_total)
}
$od=@{}; Import-Csv (Join-Path $base 'plays\ref\overdose_deaths_by_county.csv') | ForEach-Object { $od[($_.county -replace ' County','').Trim()]=[double]$_.deaths }
$rows = $ck | Group-Object county | ForEach-Object {
  $c=($_.Name -replace ' County','').Trim()
  $out=($_.Group|Measure-Object sp -Sum).Sum
  $in = if($din.ContainsKey($c)){$din[$c]}else{$null}
  $deaths = if($od.ContainsKey($c)){$od[$c]}else{$null}
  [pscustomobject]@{County=$c;MoneyIn=$in;Spent=$out;PctSpent= if($in){[math]::Round(100*$out/$in,1)}else{$null};Deaths=$deaths;InPerDeath= if($deaths){[math]::Round($in/$deaths)}else{$null}}
}
"-- Largest committed-but-idle (high money-in, low % spent; deaths>=40) --"
$rows | Where-Object {$_.MoneyIn -ge 1000000 -and $_.Deaths -ge 40} | Sort-Object PctSpent | Select-Object -First 15 County,@{n='MoneyIn';e={'{0:N0}' -f $_.MoneyIn}},@{n='Spent';e={'{0:N0}' -f $_.Spent}},PctSpent,Deaths | Format-Table -Auto | Out-String -Width 130
"-- Equity: money-IN per death, hardest-hit counties (deaths>=40) --"
$rows | Where-Object {$_.Deaths -ge 40 -and $_.InPerDeath} | Sort-Object InPerDeath | Select-Object County,@{n='MoneyIn';e={'{0:N0}' -f $_.MoneyIn}},Deaths,@{n='InPerDeath';e={'{0:N0}' -f $_.InPerDeath}} | Format-Table -Auto | Out-String -Width 130
$rows | Sort-Object Spent -Descending | Export-Csv (Join-Path $base 'plays\analysis_money_in_out.csv') -NoTypeInformation

"### TOTALS"
"Statewide money-IN (all distributions 2023-25): {0:N0}" -f (($din.Values)|Measure-Object -Sum).Sum
"Statewide money-OUT (checkbook spent): {0:N0}" -f $SPENT
"Aggregate spend-down rate: {0}%" -f [math]::Round(100*$SPENT/(($din.Values)|Measure-Object -Sum).Sum,1)