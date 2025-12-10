package icu.zyh111.aicontroller;
import org.bukkit.util.Vector;

import java.util.UUID; 

import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;


public class CommandKit implements CommandExecutor {
    
    // This method is called, when somebody uses our command
    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
            Player player = null;
            String targetName="";
            GlobalManager globalManager = GlobalManager.getInstance();
            //sender.sendMessage(args[0]);
            if (args.length == 0) {
                sender.sendMessage("Usage: /aictl <command> <player> [arguments...]");
                return false;
            }
            //sender.sendMessage("Command: "+args[0]+args[1]);
            if (args.length >= 2 && (!args[0].equals("whatisthis") && !args[0].equals("getaction") && !args[0].equals("gethealth"))){
                targetName = args[1];
                player = Bukkit.getPlayer(targetName);
                if(player==null){
                    sender.sendMessage("Player not found");
                    return false;
                }
            }
            
            String kitType = args[0].toLowerCase();
            Utils utils = new Utils();
            switch (kitType) {
                
                case "lookat":
                    if(args.length==2){
                        sender.sendMessage("Rotating, yaw=0, pitch=0");
                        return true;
                    }
                        
                    if(args.length==3){
                            sender.sendMessage("Rotating, yaw="+args[2]+", pitch=0");
                            utils.rotateView(player, Double.parseDouble(args[2]),0);
                            return true;
                    }
                    if(args.length==4){
                            sender.sendMessage("Rotating, yaw="+args[2]+", pitch="+args[3]);
                            utils.rotateView(player, Double.parseDouble(args[2]),Double.parseDouble(args[3]));
                            return true;
                    }
                    break;

                case "whatisee":
                    if (args.length==2){
                        sender.sendMessage(utils.sense(player,1,null));
                        return true;

                    }
                    if (args.length==6){
                        Vector v = new Vector();
                        v.setX(Integer.parseInt(args[3]));
                        v.setY(Integer.parseInt(args[4]));
                        v.setZ(Integer.parseInt(args[5]));
                        sender.sendMessage(utils.sense(player,Integer.parseInt(args[2]),v));
                        return true;
                    }
                    sender.sendMessage("usage: /aictl whatisee <player> or /aictl whatisee <player> <range> <X> <Y> <Z>");
                    return false;
                case "showpath":
                    if (args.length ==5) {
                        utils.spawnParticle(player,Integer.parseInt(args[2]),Integer.parseInt(args[3]),Integer.parseInt(args[4]));
                        return true;
                    }
                    else {
                        sender.sendMessage("Usage: /aictl showpath <player> <pathX> <pathY> <pathZ>");
                        return false;
                    }
                    
                case "whereami":
                    if (args.length==2){
                        sender.sendMessage(utils.whereami(player));
                        return true;
                    }
                    else sender.sendMessage("Usage: /aictl whereami {player}");
                    
                    return false;
                
                case "whatisthis":
                    if (args.length==4){
                        Vector temp=new Vector();
                        temp.setX(Integer.parseInt(args[1])).setY(Integer.parseInt(args[2])).setZ(Integer.parseInt(args[3]));
                        sender.sendMessage(utils.sense_1(temp));
                        return true;
                    }   
                    else {
                        sender.sendMessage("Return the block id which in <X> <Y> <Z>, Usage: /aictl whatisthis <X> <Y> <Z> ");
                        return false;
                }
                
                case "say":
                   
                    if (args.length==3){
                        sender.sendMessage(utils.say(player,args[2] ));
                        return true;
                    }
                    if (args.length>=3){
                        String message ="";
                        for (int i=2; i<args.length; i++){
                            message+=args[i]+" ";
                        }
                        sender.sendMessage(utils.say(player,message));
                        return true;
                    }
                    else sender.sendMessage("Let somebody say a message, Usage: /aictl say <player> <message>");
                    return false;

                case "senseentities":
                    if (args.length == 3) {
                        int range = Integer.parseInt(args[2]);
                        sender.sendMessage(utils.senseEntities(player, range));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl senseentities <player> <range>");
                        return false;
                    }

                case "lockonentity":
                    if (args.length == 3) {
                        UUID entityUUID = UUID.fromString(args[2]);
                        sender.sendMessage(utils.lockOnEntity(player, entityUUID));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl lockonentity <player> <entityUUID>");
                        return false;
                    }

                case "switch":
                    if (args.length == 3) {
                        utils.moveItemToMainHand(player, Integer.parseInt(args[2]));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl switch <player> <slotid>");
                        return false;
                    }
                case "getaction":
                    if (args.length == 2) {
                        UUID entityUUID = UUID.fromString(args[1]);
                        sender.sendMessage(utils.getAction(entityUUID));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl getaction <uuid>");
                        return false;
                    }
                case "getstate":
                    if (args.length == 2) {
                        sender.sendMessage(globalManager.getPlayerState(args[1]));
                        globalManager.removePlayerState(args[1]);
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl getstate <player>");
                        return false;
                    }
                
                case "status":
                    if (args.length == 2) {
                        sender.sendMessage(utils.getPlayerStatus(player));
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl getstate <player>");
                        return false;
                    }

                case "gethealth":
                    if (args.length == 2) {
                        UUID entityUUID = UUID.fromString(args[1]);
                        sender.sendMessage(utils.getEntityHealth(entityUUID)+"");
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl gethealth <UUID>");
                        return false;
                    }
                case "use_once":
                    if (args.length == 2) {
                        EventsListener eventsListener = new EventsListener();
                        eventsListener.runCommand(sender, "player "+ args[1]+ " use once", result -> {
                            sender.sendMessage("Command result: " + result);
                        });
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl use_once <player>");
                        return false;
                    }
                
                case "getboxcenter":
                    if (args.length == 5) {
                        sender.sendMessage(utils.getBlockBoundingBoxCenter(player, Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4])));
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl getboxcenter <player> <X> <Y> <Z>");
                        return false;
                    }
                case "getchestinfo":
                    if (args.length ==5 ) {
                        Vector temp=new Vector();
                        temp.setX(Integer.parseInt(args[2])).setY(Integer.parseInt(args[3])).setZ(Integer.parseInt(args[4]));
                        sender.sendMessage(utils.getChestInfo(player,temp));
                        return true;
                    }
                    else{
                        sender.sendMessage("Usage: /aictl getchestinfo <player> <X> <Y> <Z>0");
                        return false;
                    }
                
                case "chest2inv":
                    if (args.length == 7) {
                        Vector chestLoc = new Vector(Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4]));
                        int chestSlot = Integer.parseInt(args[5]);
                        int playerSlot = Integer.parseInt(args[6]);
                        String result = utils.moveChestItemToPlayerInventory(player, chestLoc, chestSlot, playerSlot);
                        sender.sendMessage(result);
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl chest2inv <player> <chestX> <chestY> <chestZ> <chestSlot> <playerSlot>");
                        return false;
                    }
                
                case "inv2chest":
                    if (args.length == 7) {
                        Vector chestLoc = new Vector(Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4]));
                        int playerSlot = Integer.parseInt(args[5]);
                        int chestSlot = Integer.parseInt(args[6]);
                        String result = utils.movePlayerInventoryItemToChest(player, chestLoc, playerSlot, chestSlot);
                        sender.sendMessage(result);
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl inv2chest <player> <chestX> <chestY> <chestZ> <playerSlot> <chestSlot>");
                        return false;
                    }

                    case "getfurnaceinfo":
                    if (args.length == 5) {
                        Vector temp = new Vector(Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4]));
                        sender.sendMessage(utils.getFurnaceInfo(player, temp));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl getfurnaceinfo <player> <X> <Y> <Z>");
                        return false;
                    }
                
                case "furnace2inv":
                    if (args.length == 7) {
                        Vector furnaceLoc = new Vector(Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4]));
                        int furnaceSlot = Integer.parseInt(args[5]);
                        int playerSlot = Integer.parseInt(args[6]);
                        sender.sendMessage(utils.moveFurnaceItemToPlayerInventory(player, furnaceLoc, furnaceSlot, playerSlot));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl furnace2inv <player> <X> <Y> <Z> <furnaceSlot> <playerSlot>");
                        return false;
                    }
                
                case "inv2furnace":
                    if (args.length == 7) {
                        Vector furnaceLoc = new Vector(Integer.parseInt(args[2]), Integer.parseInt(args[3]), Integer.parseInt(args[4]));
                        int playerSlot = Integer.parseInt(args[5]);
                        int furnaceSlot = Integer.parseInt(args[6]);
                        sender.sendMessage(utils.movePlayerInventoryItemToFurnace(player, furnaceLoc, playerSlot, furnaceSlot));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl inv2furnace <player> <X> <Y> <Z> <playerSlot> <furnaceSlot>");
                        return false;
                    }
                case "gettargetblock":
                    if (args.length == 2) {
                        sender.sendMessage(utils.gettargetblock(player));
                        return true;
                    } else {
                        sender.sendMessage("Usage: /aictl gettargetblock <player>");
                        return false;
                    }
                
                default:
                    sender.sendMessage("Unknown type: " + kitType);
                    break;
            }
        return true;
    }
}