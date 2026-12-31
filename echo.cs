namespace UdmServer;

internal static class echo
{
    public static bool xacNhan(string? command)
    {
        if (command == null)
            return false;

        string text = command.Trim();

        if (text.Length < 4)
            return false;

        string dau = text.Substring(0, 4).ToUpper();
        if (dau != "ECHO")
            return false;

        return text.Length == 4 || text[4] == ' ' || text[4] == '\t';
    }

    public static string kqct(string? command)
    {
        if (command == null)
            return "";

        string text = command.Trim();

        if (text.Length <= 4)
            return "";

        string noiDung = text.Substring(4);
        return noiDung.Trim();
    }
}
