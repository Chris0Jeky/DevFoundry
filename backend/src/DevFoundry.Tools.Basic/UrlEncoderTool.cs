using System.Text;
using DevFoundry.Core;

namespace DevFoundry.Tools.Basic;

public sealed class UrlEncoderTool : ITool
{
    public ToolDescriptor Descriptor { get; } = new()
    {
        Id = "encoding.url",
        DisplayName = "URL Encoder/Decoder",
        Description = "Encode or decode URL strings (percent encoding).",
        Category = ToolCategory.Encoding,
        Tags = new[] { "url", "encode", "decode", "percent", "uri" },
        Parameters = new[]
        {
            new ToolParameterDescriptor
            {
                Name = "mode",
                DisplayName = "Mode",
                Description = "Operation mode: 'encode' or 'decode'",
                Type = "string",
                DefaultValue = "encode"
            }
        }
    };

    public ToolResult Execute(ToolInput input)
    {
        if (string.IsNullOrWhiteSpace(input.Text))
        {
            return new ToolResult
            {
                Success = false,
                ErrorMessage = "No input text provided."
            };
        }

        var mode = input.Parameters.TryGetValue("mode", out var m) && m is string modeStr
            ? modeStr.ToLowerInvariant()
            : "encode";

        try
        {
            string result = mode switch
            {
                "encode" => Uri.EscapeDataString(input.Text),
                "decode" => StrictUnescape(input.Text),
                _ => throw new ArgumentException($"Invalid mode '{mode}'. Use 'encode' or 'decode'.")
            };

            return new ToolResult
            {
                Success = true,
                OutputText = result
            };
        }
        catch (Exception ex)
        {
            return new ToolResult
            {
                Success = false,
                ErrorMessage = $"URL {mode} error: {ex.Message}"
            };
        }
    }

    private static readonly UTF8Encoding StrictUtf8 = new(encoderShouldEmitUTF8Identifier: false, throwOnInvalidBytes: true);

    // Uri.UnescapeDataString leaves malformed sequences such as "%ZZ" or a lone
    // "%E4" in place and reports success, so decode strictly instead.
    private static string StrictUnescape(string text)
    {
        var bytes = new List<byte>(text.Length);

        for (var i = 0; i < text.Length; i++)
        {
            var c = text[i];
            if (c == '%')
            {
                if (i + 2 >= text.Length || !IsHex(text[i + 1]) || !IsHex(text[i + 2]))
                {
                    throw new FormatException($"Invalid percent-encoding at position {i}.");
                }

                bytes.Add(Convert.ToByte(text.Substring(i + 1, 2), 16));
                i += 2;
            }
            else
            {
                var charLength = char.IsSurrogatePair(text, i) ? 2 : 1;
                bytes.AddRange(Encoding.UTF8.GetBytes(text.Substring(i, charLength)));
                i += charLength - 1;
            }
        }

        try
        {
            return StrictUtf8.GetString(bytes.ToArray());
        }
        catch (DecoderFallbackException)
        {
            throw new FormatException("Percent-encoded bytes are not valid UTF-8.");
        }
    }

    private static bool IsHex(char c) => Uri.IsHexDigit(c);
}
