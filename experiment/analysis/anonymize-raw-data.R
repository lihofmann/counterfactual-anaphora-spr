# Anonymize the raw PCIbex results file
#
# Input:  ../data/raw/results.csv             original PCIbex results (NOT in the repository)
# Output: ../data/raw/results-anonymized.csv  the published raw data
#
# Changes:
#   - column 2 (MD5 hash of the participant's IP address) is replaced by a
#     participant number (in order of first appearance);
#   - the Prolific ID entered in the questionnaire (field "id") is removed;
#   - the "# USER AGENT" comment lines (browser and operating system) are removed.
# Everything else is kept unchanged, so data-preprocessing.R runs on the
# anonymized file exactly as on the original.

# run from the folder of this script
if (requireNamespace("rstudioapi", quietly = TRUE) && rstudioapi::isAvailable()) {
  setwd(dirname(rstudioapi::getSourceEditorContext()$path))
}

raw_file <- "../data/raw/results.csv"
out_file <- "../data/raw/results-anonymized.csv"

lines <- readLines(raw_file, encoding = "UTF-8")
is_comment <- startsWith(lines, "#")

# comment lines: drop user agents, update the column description
lines <- lines[!grepl("^# USER AGENT:", lines)]
is_comment <- startsWith(lines, "#")
lines <- sub("^# 2\\. MD5 hash of participant's IP address\\.",
             "# 2. Participant number (replaces the MD5 hash of the IP address).", lines)

# data lines: replace the IP hash (column 2) by a participant number
hash_pattern <- "^([^,]*),([0-9a-f]{32}),"
hashes <- sub(paste0(hash_pattern, ".*$"), "\\2", lines[!is_comment])
stopifnot(all(grepl("^[0-9a-f]{32}$", hashes)))
participant <- match(hashes, unique(hashes))
lines[!is_comment] <- mapply(function(l, p) sub(hash_pattern, paste0("\\1,", p, ","), l),
                             lines[!is_comment], participant, USE.NAMES = FALSE)

# remove the Prolific ID (questionnaire field "id")
id_pattern <- "^([^,]*,[^,]*,Form,[^,]*,[^,]*,questionnaire,[^,]*,id),[^,]*(,.*)?$"
lines <- sub(id_pattern, "\\1,REMOVED\\2", lines)

writeLines(lines, out_file, useBytes = TRUE)

# checks
out <- readLines(out_file, encoding = "UTF-8")
stopifnot(!any(grepl("[0-9a-f]{32}", out[!startsWith(out, "#")] |> substr(1, 60))))
cat(length(unique(participant)), "participants;",
    sum(grepl(",questionnaire,[^,]*,id,REMOVED", out)), "Prolific IDs removed\n")
