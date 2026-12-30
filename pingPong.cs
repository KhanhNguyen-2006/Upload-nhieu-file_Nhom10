namespace UdmServer;

internal static class pingPong 
{
   public static bool xacNhan(string? command) 
   {
       if (command == null) 
       {
       return false;
       }
       string kq = command.Trim().ToUpperInvariant();
       return kq == "PING";
   }
   public static string kqct() 
   {
      return "PONG";
   }
}
