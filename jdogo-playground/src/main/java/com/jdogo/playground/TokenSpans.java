package com.jdogo.playground;

import com.knuddels.jtokkit.Encodings;
import com.knuddels.jtokkit.api.Encoding;
import com.knuddels.jtokkit.api.EncodingRegistry;
import com.knuddels.jtokkit.api.EncodingType;
import com.knuddels.jtokkit.api.IntArrayList;

import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CharsetDecoder;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Splits text into the pieces a BPE tokenizer sees, so the studio can show token boundaries.
 * A token that ends in the middle of a multi-byte character is merged with the next one,
 * so every returned piece is valid text and the pieces join back to the input exactly.
 */
final class TokenSpans {

    /** Upper bound on the text accepted, in characters. */
    static final int MAX_CHARS = 50_000;

    private static final EncodingRegistry REGISTRY = Encodings.newDefaultEncodingRegistry();

    record Result(String encoding, int tokens, List<String> pieces) {}

    private TokenSpans() {}

    static Result split(String text, String encodingName) {
        if (text == null) {
            text = "";
        }
        if (text.length() > MAX_CHARS) {
            throw new IllegalArgumentException("Text is longer than " + MAX_CHARS + " characters");
        }
        boolean o200k = "o200k".equalsIgnoreCase(encodingName) || "o200k_base".equalsIgnoreCase(encodingName);
        Encoding encoding = REGISTRY.getEncoding(o200k ? EncodingType.O200K_BASE : EncodingType.CL100K_BASE);

        IntArrayList ids = encoding.encode(text);
        List<String> pieces = new ArrayList<>(ids.size());
        CharsetDecoder decoder = StandardCharsets.UTF_8.newDecoder()
                .onMalformedInput(CodingErrorAction.REPORT)
                .onUnmappableCharacter(CodingErrorAction.REPORT);
        ByteArrayOutputStream pending = new ByteArrayOutputStream();
        IntArrayList one = new IntArrayList(1);
        for (int i = 0; i < ids.size(); i++) {
            one.clear();
            one.add(ids.get(i));
            pending.writeBytes(encoding.decodeBytes(one));
            try {
                pieces.add(decoder.decode(ByteBuffer.wrap(pending.toByteArray())).toString());
                pending.reset();
            } catch (CharacterCodingException incompleteCharacter) {
                // Part of a multi-byte character: keep the bytes and join them with the next token.
            }
        }
        if (pending.size() > 0) {
            pieces.add(new String(pending.toByteArray(), StandardCharsets.UTF_8));
        }
        return new Result(o200k ? "o200k_base" : "cl100k_base", ids.size(), pieces);
    }
}
