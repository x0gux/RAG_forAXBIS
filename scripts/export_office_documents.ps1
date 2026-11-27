param([Parameter(Mandatory=$true)][string]$RequestPath)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$requests = Get-Content -LiteralPath $RequestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$results = [System.Collections.Generic.List[object]]::new()
$word = $null
$excel = $null

try {
    foreach ($request in $requests) {
        $document = $null
        $workbook = $null
        $result = [ordered]@{
            source_path = $request.source_path
            status = 'failed'
            markdown = $null
            error = $null
            sheet_count = 0
            nonempty_cells = 0
        }
        try {
            if ($request.extension -eq '.xlsx') {
                if ($null -eq $excel) {
                    # 새 COM 인스턴스만 소유하며 사용자가 열어 둔 Office에는 연결하지 않는다.
                    $excel = New-Object -ComObject Excel.Application
                    $excel.Visible = $false
                    $excel.DisplayAlerts = $false
                    $excel.AskToUpdateLinks = $false
                    $excel.AutomationSecurity = 3
                }
                $workbook = $excel.Workbooks.Open($request.absolute_path, 0, $true)
                $lines = [System.Collections.Generic.List[string]]::new()
                foreach ($sheet in $workbook.Worksheets) {
                    $result.sheet_count++
                    $lines.Add('## ' + $sheet.Name)
                    $lines.Add('')
                    $range = $sheet.UsedRange
                    $values = $range.Value2
                    for ($row = 1; $row -le $range.Rows.Count; $row++) {
                        $cells = [System.Collections.Generic.List[string]]::new()
                        for ($column = 1; $column -le $range.Columns.Count; $column++) {
                            $value = if ($values -is [Array]) { $values.GetValue($row, $column) } else { $values }
                            if ($null -ne $value -and [string]$value -ne '') {
                                $cell = $range.Cells.Item($row, $column)
                                $display = [string]$cell.Text
                                if ([string]::IsNullOrWhiteSpace($display) -or $display -match '^#+$') {
                                    $display = [Convert]::ToString($value, [Globalization.CultureInfo]::InvariantCulture)
                                }
                                if ($cell.HasFormula) {
                                    $display += ' (formula: ' + [string]$cell.Formula + ')'
                                }
                                $display = $display.Replace("`r`n", '<br>').Replace("`r", '<br>').Replace("`n", '<br>')
                                $cells.Add($cell.Address($false, $false) + ': ' + $display)
                                $result.nonempty_cells++
                                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($cell)
                            }
                        }
                        if ($cells.Count -gt 0) { $lines.Add('- ' + [string]::Join(' ; ', $cells.ToArray())) }
                    }
                    $lines.Add('')
                    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($range)
                    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($sheet)
                }
                if ($result.nonempty_cells -eq 0) { throw '통합 문서에 읽을 수 있는 셀이 없습니다.' }
                $result.markdown = [string]::Join("`n", $lines.ToArray())
            } elseif ($request.extension -in @('.txt', '.md', '.csv')) {
                if ($null -eq $word) {
                    $word = New-Object -ComObject Word.Application
                    $word.Visible = $false
                    $word.DisplayAlerts = 0
                    $word.AutomationSecurity = 3
                }
                # PDF를 Word로 직접 열면 원시 바이너리를 반환할 수 있어 텍스트 형식만 허용한다.
                $document = $word.Documents.Open($request.absolute_path, $false, $true, $false)
                $result.markdown = [string]$document.Content.Text
            } else {
                throw 'Office 내보내기를 지원하지 않는 문서 형식입니다.'
            }
            if ([string]::IsNullOrWhiteSpace($result.markdown) -or $result.markdown.TrimStart().StartsWith('BMS DocuRay')) {
                throw 'Office가 보호 헤더 대신 읽을 수 있는 본문을 반환하지 않았습니다.'
            }
            $result.status = 'exported'
        } catch {
            $result.error = $_.Exception.Message
        } finally {
            if ($null -ne $document) {
                $document.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
            }
            if ($null -ne $workbook) {
                $workbook.Close($false)
                [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($workbook)
            }
        }
        $results.Add([pscustomobject]$result)
    }
} finally {
    if ($null -ne $word) {
        $word.Quit()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
    }
    if ($null -ne $excel) {
        $excel.Quit()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
    }
}
ConvertTo-Json -InputObject $results.ToArray() -Depth 5 -Compress
