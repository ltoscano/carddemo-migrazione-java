import dev.migration.cards.application.CardExportJob;
import dev.migration.cards.domain.Card;
import dev.migration.cards.infrastructure.CardRecordCodec;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Thin bridge between the acceptance harness and the dev.migration "cards" skeleton (compiled classes only).
 *   run-cbact02c <input/CARDDATA.txt> <out-dir>   -> out/stdout (CardExportJob lines), out/rc
 *   roundtrip-carddata <in> <out>                  -> parse every record with CardRecordCodec and format it back
 * The input is read in file order, which is ascending CARD-NUM (KSDS order), as CBACT02C reads CARDFILE.
 */
public class AcceptanceRunner {
    public static void main(String[] a) throws IOException {
        List<String> in = Files.readAllLines(Path.of(a[1]), StandardCharsets.ISO_8859_1);
        List<Card> cards = new ArrayList<>();
        for (String rec : in) cards.add(CardRecordCodec.parse(rec));
        switch (a[0]) {
            case "run-cbact02c" -> {
                List<String> out = new CardExportJob().run(cards);
                Files.write(Path.of(a[2], "stdout"), (String.join("\n", out) + "\n").getBytes(StandardCharsets.ISO_8859_1));
                Files.writeString(Path.of(a[2], "rc"), "0\n");
            }
            case "roundtrip-carddata" -> {
                StringBuilder sb = new StringBuilder();
                for (Card c : cards) sb.append(CardRecordCodec.format(c)).append('\n');
                Files.write(Path.of(a[2]), sb.toString().getBytes(StandardCharsets.ISO_8859_1));
            }
            default -> throw new IllegalArgumentException(a[0]);
        }
    }
}
